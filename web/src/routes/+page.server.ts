import { applyFilters, listProblems, readFilters, summary } from '$lib/server/problems';
import { requireUser } from '$lib/server/guard';
import { attemptedSlugs, solvedSlugs } from '$lib/server/submissions';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async ({ url, locals }) => {
	const user = requireUser(locals);
	const [all, solved, attempted] = await Promise.all([listProblems(), solvedSlugs(user.id), attemptedSlugs(user.id)]);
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
