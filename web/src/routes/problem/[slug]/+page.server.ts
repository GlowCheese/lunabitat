import { error } from '@sveltejs/kit';
import { requireUser } from '$lib/server/guard';
import { renderMarkdown } from '$lib/server/markdown';
import { getProblem, getSamples, listProblems, similarTo } from '$lib/server/problems';
import { listSubmissions } from '$lib/server/submissions';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async ({ params, locals }) => {
	const user = requireUser(locals);
	const problem = await getProblem(params.slug);
	if (!problem) error(404, 'Problem not found');
	return {
		html: renderMarkdown(problem.statement),
		similar: similarTo(problem, await listProblems()),
		recent: await listSubmissions(user.id, problem.slug, 5),
		// Streamed: the first view after a change to the problem draws the samples (a few seconds).
		samples: getSamples(problem.slug)
			.then(({ samples, reference }) => ({ samples, reference }))
			.catch((e) => {
				console.error(`samples of ${problem.slug}`, e);
				return null;
			})
	};
};
