import { error } from '@sveltejs/kit';
import { requireUser } from '$lib/server/guard';
import { getProblem } from '$lib/server/problems';
import { getSubmission, onlineWorkers } from '$lib/server/submissions';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async ({ params, locals }) => {
	const user = requireUser(locals);
	const found = await getSubmission(Number(params.id), user.id);
	if (!found) error(404, 'Submission not found');
	const problem = await getProblem(found.submission.slug);
	const s = found.submission;
	// While it waits: which machines are on, to say why it waits (D-010).
	const machines = s.verdict === 'QUEUED' || s.verdict === 'RUNNING' ? await onlineWorkers() : [];
	const step = problem?.checkpoints?.length ? problem.checkpoints[s.checkpoint ?? 0] : undefined;
	const stepTitle = step ? `Checkpoint ${step.index + 1}: ${step.title}` : null;
	return { ...found, title: problem?.title ?? s.slug, stepTitle, machines };
};
