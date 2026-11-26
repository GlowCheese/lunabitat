import { error, fail, redirect } from '@sveltejs/kit';
import { readAnswer } from '$lib/server/answer';
import { requireUser } from '$lib/server/guard';
import { checkpointOf, getProblem, starterCode } from '$lib/server/problems';
import { createSubmission } from '$lib/server/submissions';
import type { Actions, PageServerLoad } from './$types';

/** A one-step problem; a multi-step one is answered inside an attempt (D-014). */
async function pick(slug: string) {
	const problem = await getProblem(slug);
	if (!problem) error(404, 'Problem not found');
	if (problem.checkpoints?.length) redirect(303, `/problem/${slug}/attempt`);
	return { problem, checkpoint: checkpointOf(problem, 0)! };
}

export const load: PageServerLoad = async ({ params, locals }) => {
	requireUser(locals);
	const { problem, checkpoint } = await pick(params.slug);
	const { statement: _, after: _a, ...step } = checkpoint;
	return { step, starter: starterCode(problem, 0) };
};

export const actions: Actions = {
	default: async ({ params, request, locals }) => {
		const user = requireUser(locals);
		const { problem, checkpoint } = await pick(params.slug);
		const answer = await readAnswer(await request.formData(), checkpoint.kind);
		if ('message' in answer) return fail(400, answer);
		const id = await createSubmission(user.id, problem.slug, { ...answer, needs: checkpoint.needs });
		redirect(303, `/submission/${id}`);
	}
};
