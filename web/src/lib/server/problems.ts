import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import type { Problem, ProblemSummary, Samples } from '$lib/types';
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
const SAMPLES_TTL_MS = 10 * 60 * 1000;

/**
 * The drawn sample tests of a problem and the reference score (F-007, F-009). The judge draws them
 * once per version of the problem and keeps them in its cache; `dir` is where the files are.
 */
export function getSamples(slug: string): Promise<Samples & { dir: string }> {
	const hit = samplesCache.get(slug);
	if (hit && Date.now() - hit.at < SAMPLES_TTL_MS) return hit.value;
	const value = run(PYTHON, [JUDGE, 'samples', slug], { cwd: ROOT, maxBuffer: 16 * 1024 * 1024 }).then(
		({ stdout }) => JSON.parse(stdout) as Samples & { dir: string }
	);
	value.catch(() => samplesCache.delete(slug)); // try again next time
	samplesCache.set(slug, { at: Date.now(), value });
	return value;
}

export function summary({ statement: _, ...rest }: Problem): ProblemSummary {
	return rest;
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
export function starterCode(p: Problem): string {
	const sig = new RegExp(`def ${p.entry}\\([^\\n]*`).exec(p.statement)?.[0] ?? `def ${p.entry}(*args)`;
	return `import numpy as np\n\n\n${sig.replace(/:\s*$/, '')}:\n    ...\n`;
}
