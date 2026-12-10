import path from 'node:path';
import type { Feedback, Score, Submission, TestResult, TestVisual, Verdict } from '$lib/types';
import { db } from './db';
import { DATA } from './paths';
import { checkpointCount, listProblems } from './problems';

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
	checkpoint: number;
	attempt_id: number | null;
	visuals?: TestVisual[] | null;
	feedback?: Feedback | null;
	grader?: string | null;
	variant?: number | null;
};

export const COLUMNS = ['id', 'slug', 'created_at', 'verdict', 'n_tests', 'failed_test', 'max_time', 'detail', 'tests', 'score', 'worker', 'needs', 'checkpoint', 'attempt_id', 'feedback', 'grader', 'variant'];
export type { Row as SubmissionRow };

export function toSubmission(r: Row): Submission {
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
		checkpoint: r.checkpoint || undefined,
		attempt_id: r.attempt_id ?? undefined,
		visuals: r.visuals ?? undefined,
		feedback: r.feedback ?? undefined,
		grader: r.grader ?? undefined,
		variant: r.variant ?? undefined
	};
}

/** A user's submissions outside attempts (one-step problems), newest first. */
export async function listSubmissions(userId: number, slug?: string, limit = 500): Promise<Submission[]> {
	const sql = db();
	const rows = await sql<Row[]>`
		select ${sql(COLUMNS)} from submissions
		where user_id = ${userId} and attempt_id is null ${slug ? sql`and slug = ${slug}` : sql``}
		order by id desc limit ${limit}`;
	return rows.map(toSubmission);
}


/** One of the user's submissions with its code; another user's submission counts as missing. */
export async function getSubmission(
	id: number,
	userId: number
): Promise<{ submission: Submission; code: string; uploadName: string | null } | null> {
	if (!Number.isInteger(id) || id <= 0) return null;
	const sql = db();
	const [row] = await sql<(Row & { code: string; upload_name: string | null })[]>`
		select ${sql([...COLUMNS, 'visuals', 'code', 'upload_name'])} from submissions where id = ${id} and user_id = ${userId}`;
	return row ? { submission: toSubmission(row), code: row.code, uploadName: row.upload_name } : null;
}

/** Problems the user has solved: an AC submission, or for a multi-step problem an AC attempt (D-014). */
export async function solvedSlugs(userId: number): Promise<Set<string>> {
	const rows = await db()<{ slug: string }[]>`
		select distinct slug from submissions where user_id = ${userId} and verdict = 'AC' and attempt_id is null`;
	const multi = new Set((await listProblems()).filter((p) => checkpointCount(p) > 1).map((p) => p.slug));
	const solved = new Set(rows.map((r) => r.slug).filter((s) => !multi.has(s)));
	// An attempt counts once its last checkpoint is AC, even before the web settles it (attempts.ts).
	const attempts = await db()<{ slug: string }[]>`
		select distinct a.slug from attempts a where a.user_id = ${userId} and (a.verdict = 'AC' or
			(select count(distinct s.checkpoint) from submissions s where s.attempt_id = a.id and s.verdict = 'AC') >= a.checkpoints)`;
	for (const r of attempts) solved.add(r.slug);
	return solved;
}

export async function attemptedSlugs(userId: number): Promise<Set<string>> {
	const rows = await db()<{ slug: string }[]>`
		select slug from submissions where user_id = ${userId} union select slug from attempts where user_id = ${userId}`;
	return new Set(rows.map((r) => r.slug));
}

/**
 * Queue a submission; the machines are woken by the database (D-010, migration 003). It answers
 * one checkpoint (D-011) with code, or with an uploaded predictions file (`code` is then empty).
 */
export async function createSubmission(
	userId: number,
	slug: string,
	answer: { code: string; checkpoint?: number; attemptId?: number; needs?: string[]; upload?: { name: string; data: Buffer }; grader?: string; variant?: number }
): Promise<number> {
	const needs = answer.needs ?? [];
	const [row] = await db()<{ id: number }[]>`
		insert into submissions (user_id, slug, code, checkpoint, attempt_id, needs, upload, upload_name, grader, variant)
		values (${userId}, ${slug}, ${answer.code}, ${answer.checkpoint ?? 0}, ${answer.attemptId ?? null},
			${`{${needs.join(',')}}`}::text[], ${answer.upload?.data ?? null}, ${answer.upload?.name ?? null}, ${answer.grader ?? null},
			${answer.variant ?? null})
		returning id`;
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
