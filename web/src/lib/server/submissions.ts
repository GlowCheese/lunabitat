import { execFile } from 'node:child_process';
import fs from 'node:fs/promises';
import path from 'node:path';
import type { Submission } from '$lib/types';
import { DATA, JUDGE, PYTHON, ROOT } from './paths';

const DIR = path.join(DATA, 'submissions');
const JUDGE_TIMEOUT_MS = 15 * 60 * 1000;

const metaPath = (id: number) => path.join(DIR, String(id), 'meta.json');
const codePath = (id: number) => path.join(DIR, String(id), 'solution.py');

async function ids(): Promise<number[]> {
	try {
		return (await fs.readdir(DIR)).map(Number).filter((n) => Number.isInteger(n) && n > 0);
	} catch {
		return [];
	}
}

async function readMeta(id: number): Promise<Submission | null> {
	try {
		return JSON.parse(await fs.readFile(metaPath(id), 'utf8')) as Submission;
	} catch {
		return null;
	}
}

async function writeMeta(sub: Submission): Promise<void> {
	const tmp = metaPath(sub.id) + '.tmp';
	await fs.writeFile(tmp, JSON.stringify(sub, null, '\t'));
	await fs.rename(tmp, metaPath(sub.id));
}

/** Newest first. */
export async function listSubmissions(slug?: string): Promise<Submission[]> {
	const all = await Promise.all((await ids()).map(readMeta));
	return all
		.filter((s): s is Submission => s !== null && (!slug || s.slug === slug))
		.sort((a, b) => b.id - a.id);
}

export async function getSubmission(id: number): Promise<{ submission: Submission; code: string } | null> {
	const submission = await readMeta(id);
	if (!submission) return null;
	const code = await fs.readFile(codePath(id), 'utf8').catch(() => '');
	return { submission, code };
}

export async function solvedSlugs(): Promise<Set<string>> {
	return new Set((await listSubmissions()).filter((s) => s.verdict === 'AC').map((s) => s.slug));
}

export async function createSubmission(slug: string, code: string): Promise<number> {
	await fs.mkdir(DIR, { recursive: true });
	let id = Math.max(0, ...(await ids())) + 1;
	for (;;) {
		try {
			await fs.mkdir(path.join(DIR, String(id)));
			break;
		} catch (e) {
			if ((e as NodeJS.ErrnoException).code !== 'EEXIST') throw e;
			id += 1;
		}
	}
	await fs.writeFile(codePath(id), code);
	await writeMeta({ id, slug, created: new Date().toISOString(), verdict: 'QUEUED' });
	enqueue(id);
	return id;
}

// One submission is judged at a time: the Pi is small and timings must not disturb each other.
let queue: Promise<void> = Promise.resolve();

function enqueue(id: number): void {
	queue = queue.then(() => judgeOne(id)).catch((e) => console.error(`judging ${id} failed`, e));
}

async function judgeOne(id: number): Promise<void> {
	const sub = await readMeta(id);
	if (!sub) return;
	await writeMeta({ ...sub, verdict: 'RUNNING' });
	const result = await new Promise<Partial<Submission>>((resolve) => {
		execFile(
			PYTHON,
			[JUDGE, 'run', sub.slug, codePath(id)],
			{ cwd: ROOT, timeout: JUDGE_TIMEOUT_MS, maxBuffer: 16 * 1024 * 1024 },
			(error, stdout, stderr) => {
				if (!error) {
					try {
						resolve(JSON.parse(stdout) as Partial<Submission>);
						return;
					} catch {
						// fall through to a judge error
					}
				}
				resolve({ verdict: 'JUDGE_ERROR', detail: (stderr || String(error ?? '')).slice(-4000) });
			}
		);
	});
	await writeMeta({ ...sub, ...result, id: sub.id, slug: sub.slug, created: sub.created });
}

/** After a restart, judge again whatever was waiting or running. */
export async function resumePending(): Promise<void> {
	for (const sub of (await listSubmissions()).reverse()) {
		if (sub.verdict === 'QUEUED' || sub.verdict === 'RUNNING') enqueue(sub.id);
	}
}
