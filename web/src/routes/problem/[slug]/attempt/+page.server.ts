import { error, redirect } from '@sveltejs/kit';
import { listAttempts, openAttempt, startAttempt } from '$lib/server/attempts';
import { requireUser } from '$lib/server/guard';
import { getProblem } from '$lib/server/problems';
import type { Actions, PageServerLoad } from './$types';

/** A multi-step problem (D-014); a one-step one is answered on its submit page. */
async function multiStep(slug: string) {
	const problem = await getProblem(slug);
	if (!problem) error(404, 'Problem not found');
	if (!problem.checkpoints?.length) redirect(303, `/problem/${slug}/submit`);
	return problem;
}

/** The open attempt if there is one; else the past attempts and a way to start a new one. */
export const load: PageServerLoad = async ({ params, locals }) => {
	const user = requireUser(locals);
	const problem = await multiStep(params.slug);
	const open = await openAttempt(user.id, problem.slug);
	if (open) redirect(303, `/problem/${problem.slug}/attempt/${open.id}`);
	return { attempts: await listAttempts(user.id, problem.slug, 50) };
};

export const actions: Actions = {
	start: async ({ params, locals }) => {
		const user = requireUser(locals);
		const problem = await multiStep(params.slug);
		const id = await startAttempt(user.id, problem);
		redirect(303, `/problem/${problem.slug}/attempt/${id}`);
	}
};
