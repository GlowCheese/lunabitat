import { error } from '@sveltejs/kit';
import { requireUser } from '$lib/server/guard';
import { renderMarkdown } from '$lib/server/markdown';
import { getProblem, listProblems, similarTo } from '$lib/server/problems';
import { listSubmissions } from '$lib/server/submissions';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async ({ params, locals }) => {
	const user = requireUser(locals);
	const problem = await getProblem(params.slug);
	if (!problem) error(404, 'Problem not found');
	return {
		html: renderMarkdown(problem.statement),
		similar: similarTo(problem, await listProblems()),
		submissions: await listSubmissions(user.id, problem.slug, 10)
	};
};
