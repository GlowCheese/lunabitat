import { error } from '@sveltejs/kit';
import { listEntries, openAttempt } from '$lib/server/attempts';
import { requireUser } from '$lib/server/guard';
import { renderMarkdown } from '$lib/server/markdown';
import { checkpointOf, deliverable, getProblem, getSamples, listProblems, similarTo } from '$lib/server/problems';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async ({ params, locals }) => {
	const user = requireUser(locals);
	const problem = await getProblem(params.slug);
	if (!problem) error(404, 'Problem not found');
	const common = {
		similar: similarTo(problem, await listProblems()),
		recent: await listEntries(user.id, problem.slug, 5),
		html: renderMarkdown(problem.statement)
	};
	if (problem.checkpoints?.length) {
		// D-014: the statement is an overview; the checkpoints' briefs are pages of an attempt.
		return {
			...common,
			multi: true,
			steps: problem.checkpoints.map(deliverable),
			open: await openAttempt(user.id, problem.slug),
			samples: null
		};
	}
	const c = checkpointOf(problem, 0)!;
	return {
		...common,
		multi: false,
		steps: [deliverable(c)],
		open: null,
		// Streamed: the first view after a change to the problem draws the samples (a few seconds).
		samples: getSamples(problem.slug, 0)
			.then(({ samples, reference, inputs }) => ({ samples, reference, inputs }))
			.catch((e) => {
				console.error(`samples of ${problem.slug}`, e);
				return null;
			})
	};
};
