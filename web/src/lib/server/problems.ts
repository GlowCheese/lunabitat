import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import type { AnswerField, Checkpoint, Problem, ProblemSummary, Samples } from '$lib/types';
import { renderMarkdown } from './markdown';
import { JUDGE, PYTHON, ROOT } from './paths';

const run = promisify(execFile);
const TTL_MS = 10_000;
let cache: { at: number; list: Problem[] } | null = null;

/** Every problem, easiest first. Read through the judge so both sides parse problem files the same way. */
export async function listProblems(): Promise<Problem[]> {
	if (cache && Date.now() - cache.at < TTL_MS) return cache.list;
	const { stdout } = await run(PYTHON, [JUDGE, 'list'], { cwd: ROOT, maxBuffer: 64 * 1024 * 1024 });
	const list = (JSON.parse(stdout) as Problem[]).sort(
		(a, b) => a.rating - b.rating || a.slug.localeCompare(b.slug)
	);
	cache = { at: Date.now(), list };
	return list;
}

export async function getProblem(slug: string): Promise<Problem | undefined> {
	return (await listProblems()).find((p) => p.slug === slug);
}

const samplesCache = new Map<string, { at: number; value: Promise<Samples & { dir: string }> }>();
/** Checkpoint `k` of a problem, or the problem itself (as checkpoint 0) when it has none. */
export function checkpointOf(p: Problem, k: number) {
	if (!p.checkpoints?.length) {
		return k === 0 ? { index: 0, title: p.title, kind: 'code' as const, needs: p.needs, statement: p.statement, time_budget: null, entry: p.entry, libraries: p.libraries, after: null } : undefined;
	}
	return p.checkpoints[k];
}

export function checkpointCount(p: Problem): number {
	return p.checkpoints?.length || 1;
}

const SAMPLES_TTL_MS = 10 * 60 * 1000;

/**
 * The drawn sample tests of a problem and the reference score (F-007, F-009). The judge draws them
 * once per version of the problem and keeps them in its cache; `dir` is where the files are.
 */
export function getSamples(slug: string, checkpoint = 0): Promise<Samples & { dir: string }> {
	const key = `${slug}@${checkpoint}`;
	const hit = samplesCache.get(key);
	if (hit && Date.now() - hit.at < SAMPLES_TTL_MS) return hit.value;
	const args = [JUDGE, 'samples', slug, '--checkpoint', String(checkpoint)];
	const value = run(PYTHON, args, { cwd: ROOT, maxBuffer: 16 * 1024 * 1024 }).then(
		({ stdout }) => JSON.parse(stdout) as Samples & { dir: string }
	);
	value.catch(() => samplesCache.delete(key)); // try again next time
	samplesCache.set(key, { at: Date.now(), value });
	return value;
}

/** One variant's pages (F-011) and the forms of its answer checkpoints (D-018), from `judge.py page`. */
export type PageView = { variant: number | null; checkpoints: { index: number; statement: string; after: string | null; fields?: AnswerField[] }[] };
const pageCache = new Map<string, { at: number; value: Promise<PageView> }>();

export function getPage(slug: string, variant: number | null): Promise<PageView> {
	const key = `${slug}#${variant ?? '-'}`;
	const hit = pageCache.get(key);
	if (hit && Date.now() - hit.at < SAMPLES_TTL_MS) return hit.value;
	const args = [JUDGE, 'page', slug, ...(variant === null ? [] : ['--variant', String(variant)])];
	const value = run(PYTHON, args, { cwd: ROOT, maxBuffer: 16 * 1024 * 1024 }).then(({ stdout }) => JSON.parse(stdout) as PageView);
	value.catch(() => pageCache.delete(key));
	pageCache.set(key, { at: Date.now(), value });
	return value;
}

/** Whether the attempt pages need `judge.py page`: variants to fill in, or answer forms to show. */
export function needsPage(p: Problem): boolean {
	return !!p.variants || !!p.checkpoints?.some((c) => c.kind === 'answer');
}

/** A field's label as inline HTML: markdown with LaTeX, without the paragraph around it. */
function labelHtml(label: string): string {
	return renderMarkdown(label).trim().replace(/^<p>([\s\S]*)<\/p>$/, '$1');
}

/** The problem as one variant shows it: its pages filled in, its answer forms attached. */
export function withPage(p: Problem, view: PageView): Problem {
	return {
		...p,
		checkpoints: p.checkpoints?.map((c, k) => {
			const v = view.checkpoints[k];
			if (!v) return c;
			return { ...c, statement: v.statement, after: v.after, fields: v.fields?.map((f) => ({ ...f, labelHtml: labelHtml(f.label) })) };
		})
	};
}

export function summary({ statement: _, checkpoints, ...rest }: Problem): ProblemSummary {
	return { ...rest, checkpoints: checkpoints?.map(({ statement: _s, after: _a, ...c }) => c) };
}

/** The `def solve(...) -> ...` line of a statement, if it has one. */
export function signatureOf(c: Pick<Checkpoint, 'entry' | 'statement'>): string | null {
	return new RegExp(`def ${c.entry}\\([^\\n]*`).exec(c.statement)?.[0].replace(/:\s*$/, '') ?? null;
}

/** What a checkpoint asks for, for the overview of a multi-step problem (D-014). */
export function deliverable(c: Checkpoint) {
	return { index: c.index, title: c.title, kind: c.kind, entry: c.entry, signature: signatureOf(c), time_budget: c.time_budget, needs: c.needs, libraries: c.libraries };
}

export type Filters = { q: string; tag: string; min: number | null; max: number | null; status: string };

export function readFilters(params: URLSearchParams): Filters {
	const num = (key: string) => {
		const v = Number(params.get(key));
		return params.get(key) && Number.isFinite(v) ? v : null;
	};
	return {
		q: params.get('q')?.trim() ?? '',
		tag: params.get('tag') ?? '',
		min: num('min'),
		max: num('max'),
		status: params.get('status') ?? 'all'
	};
}

export function applyFilters(list: Problem[], f: Filters, solved: Set<string>): Problem[] {
	const q = f.q.toLowerCase();
	return list.filter(
		(p) =>
			(!q || p.title.toLowerCase().includes(q) || p.slug.includes(q)) &&
			(!f.tag || p.tags.includes(f.tag)) &&
			(f.min === null || p.rating >= f.min) &&
			(f.max === null || p.rating <= f.max) &&
			(f.status !== 'solved' || solved.has(p.slug)) &&
			(f.status !== 'unsolved' || !solved.has(p.slug))
	);
}

/** Problems close to `p`: declared as similar, sharing tags, near in rating. */
export function similarTo(p: Problem, all: Problem[], n = 5): ProblemSummary[] {
	const score = (o: Problem) => {
		const declared = p.similar?.includes(o.slug) || o.similar?.includes(p.slug) ? 2 : 0;
		const shared = o.tags.filter((t) => p.tags.includes(t)).length;
		const jaccard = shared / new Set([...o.tags, ...p.tags]).size;
		return declared + jaccard - Math.abs(o.rating - p.rating) / 4000;
	};
	return all
		.filter((o) => o.slug !== p.slug)
		.map((o) => ({ o, s: score(o) }))
		.filter(({ s }) => s > 0)
		.sort((a, b) => b.s - a.s)
		.slice(0, n)
		.map(({ o }) => summary(o));
}

/** A ready-to-edit solution file built from the signature in the statement. */
export function starterCode(p: Problem, checkpoint = 0): string {
	const c = checkpointOf(p, checkpoint) ?? checkpointOf(p, 0)!;
	if (c.kind === 'text' || c.kind === 'answer') return ''; // a written answer or a form starts blank
	const sig = signatureOf(c) ?? `def ${c.entry}(*args)`;
	return `import numpy as np\n\n\n${sig}:\n    ...\n`;
}
