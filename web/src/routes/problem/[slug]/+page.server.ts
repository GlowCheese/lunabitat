import { error } from '@sveltejs/kit';
import { requireUser } from '$lib/server/guard';
import { renderMarkdown } from '$lib/server/markdown';
import { checkpointCount, checkpointOf, getProblem, getSamples, listProblems, similarTo } from '$lib/server/problems';
import { listSubmissions, passedCheckpoints, reachedCheckpoint } from '$lib/server/submissions';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async ({ params, locals }) => {
	const user = requireUser(locals);
	const problem = await getProblem(params.slug);
	if (!problem) error(404, 'Problem not found');
	const count = checkpointCount(problem);
	const passed = await passedCheckpoints(user.id, problem.slug);
	const reached = reachedCheckpoint(passed, count);
	// D-011: a checkpoint's statement and files show once every earlier one is AC.
	const steps = Array.from({ length: count }, (_, k) => {
		const c = checkpointOf(problem, k)!;
		const open = k <= reached;
		return {
			index: k,
			title: c.title,
			kind: c.kind,
			needs: c.needs,
			time_budget: c.time_budget,
			entry: c.entry,
			passed: passed.has(k),
			open,
			html: open ? renderMarkdown(c.statement) : null
		};
	});
	return {
		multi: !!problem.checkpoints?.length,
		intro: problem.checkpoints?.length ? renderMarkdown(problem.statement) : null,
		steps,
		similar: similarTo(problem, await listProblems()),
		recent: await listSubmissions(user.id, problem.slug, 5),
		// Streamed: the first view after a change to the problem draws the samples (a few seconds).
		samples: Promise.all(
			steps.map((st) =>
				st.open
					? getSamples(problem.slug, st.index)
							.then(({ samples, reference, inputs }) => ({ samples, reference, inputs }))
							.catch((e) => {
								console.error(`samples of ${problem.slug} checkpoint ${st.index}`, e);
								return null;
							})
					: null
			)
		)
	};
};
