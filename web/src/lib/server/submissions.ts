import path from 'node:path';
import type { Score, Submission, TestResult, TestVisual, Verdict } from '$lib/types';
import { db } from './db';
import { DATA } from './paths';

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
	worker: string | null;
	needs: string[];
	visuals?: TestVisual[] | null;
};

const COLUMNS = ['id', 'slug', 'created_at', 'verdict', 'n_tests', 'failed_test', 'max_time', 'detail', 'tests', 'score', 'worker', 'needs'];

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
		worker: r.worker ?? undefined,
		needs: r.needs?.length ? r.needs : undefined,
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

/** Queue a submission; the machines are woken by the database (D-010, migration 003). */
export async function createSubmission(userId: number, slug: string, code: string, needs: string[] = []): Promise<number> {
	const [row] = await db()<{ id: number }[]>`
		insert into submissions (user_id, slug, code, needs)
		values (${userId}, ${slug}, ${code}, ${`{${needs.join(',')}}`}::text[]) returning id`;
	return row.id;
}

/** Where pictures of submissions judged before D-010 live; newer ones are in `submission_files`. */
export function visualsDir(id: number): string {
	return path.join(DATA, 'visuals', String(id));
}

/** A picture of a submission's sample tests (F-008). */
export async function submissionFile(id: number, name: string): Promise<Buffer | null> {
	const [row] = await db()<{ data: Buffer }[]>`
		select data from submission_files where submission_id = ${id} and name = ${name}`;
	return row?.data ?? null;
}

/** Machines that reported in the last 90 seconds (D-010). */
export async function onlineWorkers(): Promise<{ name: string; caps: string[]; busy_with: number | null }[]> {
	return db()<{ name: string; caps: string[]; busy_with: number | null }[]>`
		select name, caps, busy_with from workers where last_seen > now() - interval '90 seconds' order by name`;
}

/** Whether a submission is the user's, without loading it. */
export async function ownsSubmission(id: number, userId: number): Promise<boolean> {
	if (!Number.isInteger(id) || id <= 0) return false;
	const rows = await db()`select 1 from submissions where id = ${id} and user_id = ${userId}`;
	return rows.length > 0;
}
