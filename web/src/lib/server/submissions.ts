import { spawn, type ChildProcess } from 'node:child_process';
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import type { Score, Submission, TestResult, TestVisual, Verdict } from '$lib/types';
import { db } from './db';
import { DATA, JUDGE, PYTHON, ROOT } from './paths';

const JUDGE_TIMEOUT_MS = 15 * 60 * 1000;

type Row = {
	id: number;
	slug: string;
	created_at: Date;
	verdict: Verdict;
	n_tests: number | null;
	failed_test: number | null;
	max_time: number | null;
	detail: string | null;
	tests: TestResult[] | null;
	score: Score | null;
	visuals?: TestVisual[] | null;
};

const COLUMNS = ['id', 'slug', 'created_at', 'verdict', 'n_tests', 'failed_test', 'max_time', 'detail', 'tests', 'score'];

function toSubmission(r: Row): Submission {
	return {
		id: r.id,
		slug: r.slug,
		created: r.created_at.toISOString(),
		verdict: r.verdict,
		n_tests: r.n_tests ?? undefined,
		failed_test: r.failed_test ?? undefined,
		max_time: r.max_time ?? undefined,
		detail: r.detail ?? undefined,
		tests: r.tests ?? undefined,
		score: r.score ?? undefined,
		visuals: r.visuals ?? undefined
	};
}

/** A user's submissions, newest first. */
export async function listSubmissions(userId: number, slug?: string, limit = 500): Promise<Submission[]> {
	const sql = db();
	const rows = await sql<Row[]>`
		select ${sql(COLUMNS)} from submissions
		where user_id = ${userId} ${slug ? sql`and slug = ${slug}` : sql``}
		order by id desc limit ${limit}`;
	return rows.map(toSubmission);
}

/** One of the user's submissions with its code; another user's submission counts as missing. */
export async function getSubmission(id: number, userId: number): Promise<{ submission: Submission; code: string } | null> {
	if (!Number.isInteger(id) || id <= 0) return null;
	const sql = db();
	const [row] = await sql<(Row & { code: string })[]>`
		select ${sql([...COLUMNS, 'visuals', 'code'])} from submissions where id = ${id} and user_id = ${userId}`;
	return row ? { submission: toSubmission(row), code: row.code } : null;
}

export async function solvedSlugs(userId: number): Promise<Set<string>> {
	const rows = await db()<{ slug: string }[]>`
		select distinct slug from submissions where user_id = ${userId} and verdict = 'AC'`;
	return new Set(rows.map((r) => r.slug));
}

export async function attemptedSlugs(userId: number): Promise<Set<string>> {
	const rows = await db()<{ slug: string }[]>`select distinct slug from submissions where user_id = ${userId}`;
	return new Set(rows.map((r) => r.slug));
}

export async function createSubmission(userId: number, slug: string, code: string): Promise<number> {
	const [row] = await db()<{ id: number }[]>`
		insert into submissions (user_id, slug, code) values (${userId}, ${slug}, ${code}) returning id`;
	enqueue(row.id);
	return row.id;
}

// One submission is judged at a time: the Pi is small and timings must not disturb each other.
let queue: Promise<void> = Promise.resolve();
let running: ChildProcess | null = null;
let stopping = false;

function enqueue(id: number): void {
	queue = queue.then(() => (stopping ? undefined : judgeOne(id))).catch((e) => console.error(`judging ${id} failed`, e));
}

/**
 * On shutdown: stop taking work and kill the judge in progress with its whole process group
 * (judge.py and the solution it runs). The interrupted submission stays RUNNING in the
 * database and is judged again by resumePending() on the next start.
 */
export function stopJudging(): void {
	stopping = true;
	if (running) killGroup(running);
}

async function judgeOne(id: number): Promise<void> {
	const sql = db();
	const [sub] = await sql<{ slug: string; code: string }[]>`
		update submissions set verdict = 'RUNNING' where id = ${id} returning slug, code`;
	if (!sub) return;

	const dir = await mkdtemp(path.join(os.tmpdir(), 'luna-sub-'));
	let result: Partial<Submission>;
	try {
		const file = path.join(dir, 'solution.py');
		await writeFile(file, sub.code);
		const pictures = visualsDir(id);
		await rm(pictures, { recursive: true, force: true }); // judged again after a restart
		await mkdir(pictures, { recursive: true });
		result = await runJudge(sub.slug, file, pictures);
	} finally {
		await rm(dir, { recursive: true, force: true });
	}
	if (stopping) return; // killed by shutdown: leave it RUNNING so the next start re-judges it

	await sql`
		update submissions set
			verdict = ${result.verdict ?? 'JUDGE_ERROR'},
			n_tests = ${result.n_tests ?? null},
			failed_test = ${result.failed_test ?? null},
			max_time = ${result.max_time ?? null},
			detail = ${result.detail ?? null},
			tests = ${result.tests ? sql.json(result.tests) : null},
			score = ${result.score ? sql.json(result.score) : null},
			visuals = ${result.visuals ? sql.json(result.visuals) : null}
		where id = ${id}`;
}

/** Where the pictures of a submission's sample tests live (F-008). */
export function visualsDir(id: number): string {
	return path.join(DATA, 'visuals', String(id));
}

/** Whether a submission is the user's, without loading it. */
export async function ownsSubmission(id: number, userId: number): Promise<boolean> {
	if (!Number.isInteger(id) || id <= 0) return false;
	const rows = await db()`select 1 from submissions where id = ${id} and user_id = ${userId}`;
	return rows.length > 0;
}

function runJudge(slug: string, file: string, pictures: string): Promise<Partial<Submission>> {
	return new Promise((resolve) => {
		// detached: its own process group, so killing the group also kills the solution it runs.
		const child = spawn(PYTHON, [JUDGE, 'run', slug, file, '--artifacts', pictures], { cwd: ROOT, detached: true });
		running = child;
		const out: Buffer[] = [];
		const err: Buffer[] = [];
		child.stdout.on('data', (d: Buffer) => out.push(d));
		child.stderr.on('data', (d: Buffer) => err.push(d));
		const timer = setTimeout(() => killGroup(child), JUDGE_TIMEOUT_MS);
		const done = (error: unknown) => {
			clearTimeout(timer);
			running = null;
			const stdout = Buffer.concat(out).toString('utf8');
			const stderr = Buffer.concat(err).toString('utf8');
			if (!error) {
				try {
					resolve(JSON.parse(stdout) as Partial<Submission>);
					return;
				} catch {
					// fall through to a judge error
				}
			}
			resolve({ verdict: 'JUDGE_ERROR', detail: (stderr || String(error ?? '')).slice(-4000) });
		};
		child.on('error', done);
		child.on('close', (code, signal) => done(code === 0 ? null : `judge exited with ${signal ?? `code ${code}`}`));
	});
}

function killGroup(child: ChildProcess): void {
	if (!child.pid) return;
	try {
		process.kill(-child.pid, 'SIGKILL');
	} catch {
		// already gone
	}
}

/** After a restart, judge again whatever was waiting or running, oldest first. */
export async function resumePending(): Promise<void> {
	const rows = await db()<{ id: number }[]>`
		select id from submissions where verdict in ('QUEUED', 'RUNNING') order by id`;
	for (const { id } of rows) enqueue(id);
}
