// Attempts at multi-step problems (D-014). An attempt walks through the problem's pages; each
// checkpoint is answered by submissions of the attempt until one is AC, and only the checkpoint
// being worked on takes submissions. Progress is derived from those submissions, so the judging
// machines (D-010) need not know about attempts: the web settles an attempt to AC when it sees
// the last checkpoint passed.
import type { Attempt, AttemptVerdict, Entry, Problem, Submission } from '$lib/types';
import { db } from './db';
import { renderMarkdown } from './markdown';
import { checkpointCount } from './problems';
import { COLUMNS, createSubmission, listSubmissions, toSubmission, type SubmissionRow } from './submissions';

type AttemptRow = {
	id: number;
	slug: string;
	checkpoints: number;
	started_at: Date;
	finished_at: Date | null;
	verdict: AttemptVerdict | null;
	stopped_at: number | null;
	passed_set: number[];
	pending: boolean;
	variant: number | null;
};

function toAttempt(r: AttemptRow): Attempt {
	const passedSet = new Set(r.passed_set);
	let passed = 0;
	while (passed < r.checkpoints && passedSet.has(passed)) passed += 1;
	return {
		id: r.id,
		slug: r.slug,
		checkpoints: r.checkpoints,
		started: r.started_at.toISOString(),
		finished: r.finished_at?.toISOString(),
		verdict: r.verdict ?? undefined,
		stopped_at: r.stopped_at ?? undefined,
		passed,
		current: Math.min(passed, r.checkpoints - 1),
		pending: r.pending,
		variant: r.variant ?? undefined
	};
}

/** Attempts, each with what its submissions say: the AC checkpoints and whether one is pending. */
async function selectAttempts(where: (sql: ReturnType<typeof db>) => ReturnType<ReturnType<typeof db>>, limit = 500): Promise<Attempt[]> {
	const sql = db();
	const rows = await sql<AttemptRow[]>`
		select a.id, a.slug, a.checkpoints, a.started_at, a.finished_at, a.verdict, a.stopped_at, a.variant,
			coalesce((select array_agg(distinct s.checkpoint) from submissions s where s.attempt_id = a.id and s.verdict = 'AC'), '{}') as passed_set,
			exists (select 1 from submissions s where s.attempt_id = a.id and s.verdict in ('QUEUED', 'RUNNING')) as pending
		from attempts a where ${where(sql)} order by a.id desc limit ${limit}`;
	return Promise.all(rows.map((r) => settle(toAttempt(r))));
}

/** An open attempt whose last checkpoint is AC is finished, as AC. */
async function settle(a: Attempt): Promise<Attempt> {
	if (a.finished || a.passed < a.checkpoints) return a;
	const [row] = await db()<{ finished_at: Date }[]>`
		update attempts set finished_at = now(), verdict = 'AC', stopped_at = ${a.checkpoints - 1}
		where id = ${a.id} and finished_at is null returning finished_at`;
	return { ...a, finished: (row?.finished_at ?? new Date()).toISOString(), verdict: 'AC', stopped_at: a.checkpoints - 1 };
}

export function listAttempts(userId: number, slug?: string, limit = 500): Promise<Attempt[]> {
	return selectAttempts((sql) => sql`a.user_id = ${userId} ${slug ? sql`and a.slug = ${slug}` : sql``}`, limit);
}

/** Submissions and attempts together, newest first: the rows of the submission lists. */
export async function listEntries(userId: number, slug?: string, limit = 500): Promise<Entry[]> {
	const [subs, attempts] = await Promise.all([listSubmissions(userId, slug, limit), listAttempts(userId, slug, limit)]);
	const entries: Entry[] = [
		...subs.map((s) => ({ kind: 'submission' as const, at: s.created, submission: s })),
		...attempts.map((a) => ({ kind: 'attempt' as const, at: a.started, attempt: a }))
	];
	return entries.sort((a, b) => b.at.localeCompare(a.at)).slice(0, limit);
}

/** One of the user's attempts with its submissions, oldest first; another user's counts as missing. */
export async function getAttempt(id: number, userId: number): Promise<{ attempt: Attempt; runs: Submission[] } | null> {
	if (!Number.isInteger(id) || id <= 0) return null;
	const [attempt] = await selectAttempts((sql) => sql`a.id = ${id} and a.user_id = ${userId}`, 1);
	if (!attempt) return null;
	const sql = db();
	const runs = await sql<SubmissionRow[]>`select ${sql(COLUMNS)} from submissions where attempt_id = ${id} order by id`;
	return { attempt, runs: runs.map(toSubmission) };
}

export async function openAttempt(userId: number, slug: string): Promise<Attempt | null> {
	const [a] = await selectAttempts((sql) => sql`a.user_id = ${userId} and a.slug = ${slug} and a.finished_at is null`, 1);
	return a && !a.finished ? a : null;
}

/**
 * The variant a new attempt is done on (F-011): one the user has never had, picked at random, or
 * else the one they had longest ago, so a repeat comes as late as it can. Null without variants.
 */
async function nextVariant(userId: number, problem: Problem): Promise<number | null> {
	const n = problem.variants ?? 0;
	if (!n) return null;
	const rows = await db()<{ variant: number; last: Date }[]>`
		select variant, max(started_at) as last from attempts
		where user_id = ${userId} and slug = ${problem.slug} and variant is not null group by variant`;
	const seen = new Map(rows.map((r) => [r.variant, r.last.getTime()]));
	const fresh = Array.from({ length: n }, (_, i) => i).filter((i) => !seen.has(i));
	if (fresh.length) return fresh[Math.floor(Math.random() * fresh.length)];
	return [...seen.entries()].filter(([v]) => v < n).sort((a, b) => a[1] - b[1])[0]?.[0] ?? 0;
}

/** The user's open attempt at the problem, or a new one: at most one is open per problem. */
export async function startAttempt(userId: number, problem: Problem): Promise<number> {
	const open = await openAttempt(userId, problem.slug);
	if (open) return open.id;
	const variant = await nextVariant(userId, problem);
	const [row] = await db()<{ id: number }[]>`
		insert into attempts (user_id, slug, checkpoints, variant) values (${userId}, ${problem.slug}, ${checkpointCount(problem)}, ${variant})
		on conflict (user_id, slug) where finished_at is null do nothing returning id`;
	return row?.id ?? (await openAttempt(userId, problem.slug))!.id;
}

/**
 * Finish early: the attempt takes the verdict of its last submission on the checkpoint it stopped
 * at, or UNFINISHED when there was none. Refused while a submission is being judged.
 */
export async function finishAttempt(a: Attempt): Promise<string | null> {
	if (a.finished) return null;
	if (a.pending) return 'Wait for the submission being judged before you finish.';
	const [last] = await db()<{ verdict: string }[]>`
		select verdict from submissions where attempt_id = ${a.id} and checkpoint = ${a.current} order by id desc limit 1`;
	const verdict = last?.verdict ?? 'UNFINISHED';
	await db()`
		update attempts set finished_at = now(), verdict = ${verdict}, stopped_at = ${a.current}
		where id = ${a.id} and finished_at is null`;
	return null;
}

/** Submit an answer to the checkpoint the attempt is on; why not, when it cannot take one. */
export async function submitToAttempt(
	userId: number,
	a: Attempt,
	problem: Problem,
	answer: { code: string; upload?: { name: string; data: Buffer }; grader?: string }
): Promise<{ id: number } | { refused: string }> {
	if (a.finished) return { refused: 'This attempt is finished. Start a new one from the problem page.' };
	if (a.pending) return { refused: 'Your last submission is still being judged.' };
	const step = problem.checkpoints?.[a.current];
	if (!step) return { refused: 'This checkpoint no longer exists.' };
	const id = await createSubmission(userId, problem.slug, { ...answer, checkpoint: a.current, attemptId: a.id, needs: step.needs, variant: a.variant });
	return { id };
}

/** How far the user got in any attempt: the checkpoints whose brief and samples they may see. */
export async function furthestCheckpoint(userId: number, slug: string): Promise<number> {
	const attempts = await listAttempts(userId, slug, 100);
	return Math.max(0, ...attempts.map((a) => (a.finished ? (a.stopped_at ?? 0) : a.current)));
}

// ---------------------------------------------------------------- pages

/** A page of an attempt, in order: per checkpoint its brief, submit, result and after pages; a summary last. */
export type Page = {
	kind: 'brief' | 'submit' | 'result' | 'after' | 'summary';
	checkpoint: number;
	/** Which of the brief (or after) pages this is, and how many there are. */
	part: number;
	parts: number;
	open: boolean;
	label: string;
};

const PAGE_BREAK = /^\s*<!--\s*page\s*-->\s*$/m;

function split(markdown: string | null): string[] {
	return (markdown ?? '').split(PAGE_BREAK).map((s) => s.trim()).filter(Boolean);
}

/** Whether a page can be opened: what lies beyond the checkpoint being worked on stays locked. */
function isOpen(kind: Page['kind'], k: number, a: Attempt): boolean {
	if (kind === 'summary') return !!a.finished;
	if (kind === 'after') return k < a.passed;
	return k <= (a.finished ? (a.stopped_at ?? a.current) : a.current);
}

export function attemptPages(problem: Problem, a: Attempt): Page[] {
	const pages: Page[] = [];
	const add = (kind: Page['kind'], k: number, part: number, parts: number, label: string) =>
		pages.push({ kind, checkpoint: k, part, parts, open: isOpen(kind, k, a), label });
	(problem.checkpoints ?? []).forEach((c, k) => {
		const brief = split(c.statement);
		brief.forEach((_, i) => add('brief', k, i, brief.length, brief.length > 1 ? `Brief ${i + 1}/${brief.length}` : 'Brief'));
		add('submit', k, 0, 1, 'Submit');
		add('result', k, 0, 1, 'Result');
		const after = split(c.after);
		after.forEach((_, i) => add('after', k, i, after.length, after.length > 1 ? `Debrief ${i + 1}/${after.length}` : 'Debrief'));
	});
	add('summary', -1, 0, 1, 'Summary');
	return pages;
}

/** The markdown of a brief or after page, rendered. */
export function pageHtml(problem: Problem, page: Page): string | null {
	const c = problem.checkpoints?.[page.checkpoint];
	if (!c || (page.kind !== 'brief' && page.kind !== 'after')) return null;
	const part = split(page.kind === 'brief' ? c.statement : c.after)[page.part];
	return part ? renderMarkdown(part) : null;
}

/** A text checkpoint's rubric (D-012) as HTML, and the fraction of its points needed to pass. */
export function rubricHtml(rubric: string | null | undefined): { html: string; need: number | null } | null {
	if (!rubric) return null;
	let body = rubric;
	let need: number | null = null;
	if (rubric.startsWith('---\n')) {
		const end = rubric.indexOf('\n---\n', 4);
		if (end > 0) {
			const m = /^need:\s*([0-9.]+)/m.exec(rubric.slice(4, end));
			need = m ? Number(m[1]) : null;
			body = rubric.slice(end + 5);
		}
	}
	return { html: renderMarkdown(body), need };
}

/**
 * Where an attempt opens: its summary once finished; else the result page of the checkpoint being
 * worked on if it has a submission, else the first page the user has not seen yet (the after pages
 * of the checkpoint just passed, or the brief of the current one).
 */
export function landingPage(pages: Page[], a: Attempt, runs: Submission[]): number {
	if (a.finished) return pages.findIndex((p) => p.kind === 'summary');
	const k = a.current;
	if (runs.some((r) => (r.checkpoint ?? 0) === k)) return pages.findIndex((p) => p.kind === 'result' && p.checkpoint === k);
	const afterPrevious = pages.findIndex((p) => p.kind === 'after' && p.checkpoint === k - 1);
	if (k > 0 && afterPrevious >= 0) return afterPrevious;
	return pages.findIndex((p) => p.kind === 'brief' && p.checkpoint === k);
}
