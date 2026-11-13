import { applyFilters, listProblems, readFilters, summary } from '$lib/server/problems';
import { listSubmissions } from '$lib/server/submissions';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async ({ url }) => {
	const [all, subs] = await Promise.all([listProblems(), listSubmissions()]);
	const solved = new Set(subs.filter((s) => s.verdict === 'AC').map((s) => s.slug));
	const attempted = new Set(subs.map((s) => s.slug));
	const filters = readFilters(url.searchParams);
	return {
		problems: applyFilters(all, filters, solved).map(summary),
		total: all.length,
		topics: [...new Set(all.flatMap((p) => p.topics))].sort(),
		filters,
		solved: [...solved],
		attempted: [...attempted]
	};
};
