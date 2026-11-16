import { error } from '@sveltejs/kit';
import { renderMarkdown } from '$lib/server/markdown';
import { getProblem, listProblems, similarTo } from '$lib/server/problems';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async ({ params }) => {
	const problem = await getProblem(params.slug);
	if (!problem) error(404, 'Problem not found');
	return {
		html: renderMarkdown(problem.statement),
		similar: similarTo(problem, await listProblems())
	};
};
