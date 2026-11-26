import { error, fail, redirect } from '@sveltejs/kit';
import { requireUser } from '$lib/server/guard';
import { checkpointCount, checkpointOf, getProblem, starterCode } from '$lib/server/problems';
import { createSubmission, passedCheckpoints, reachedCheckpoint } from '$lib/server/submissions';
import type { Actions, PageServerLoad } from './$types';

const MAX_CODE_BYTES = 256 * 1024;
const MAX_PREDICTIONS_BYTES = 64 * 1024 * 1024; // judge/judge.py MAX_PREDICTIONS_MB

/** The checkpoint asked for (default: the first one not passed), if the user has reached it (D-011). */
async function pick(userId: number, slug: string, asked: string | null) {
	const problem = await getProblem(slug);
	if (!problem) error(404, 'Problem not found');
	const count = checkpointCount(problem);
	const reached = reachedCheckpoint(await passedCheckpoints(userId, problem.slug), count);
	const k = asked === null || asked === '' ? reached : Number(asked);
	if (!Number.isInteger(k) || k < 0 || k > reached) error(404, 'Checkpoint not available yet');
	return { problem, k, checkpoint: checkpointOf(problem, k)! };
}

export const load: PageServerLoad = async ({ params, locals, url }) => {
	const user = requireUser(locals);
	const { problem, k, checkpoint } = await pick(user.id, params.slug, url.searchParams.get('c'));
	const { statement: _, ...step } = checkpoint;
	return { step, multi: !!problem.checkpoints?.length, starter: starterCode(problem, k) };
};

export const actions: Actions = {
	default: async ({ params, request, locals }) => {
		const user = requireUser(locals);
		const form = await request.formData();
		const { problem, k, checkpoint } = await pick(user.id, params.slug, String(form.get('checkpoint') ?? ''));
		const file = form.get('file');

		if (checkpoint.kind === 'predictions') {
			if (!(file instanceof File) || file.size === 0) return fail(400, { message: 'Choose an .npy file of predictions.', code: '' });
			if (file.size > MAX_PREDICTIONS_BYTES) return fail(400, { message: 'The file is larger than 64 MB.', code: '' });
			const data = Buffer.from(await file.arrayBuffer());
			if (data.subarray(0, 6).toString('latin1') !== '\x93NUMPY') {
				return fail(400, { message: 'This is not an .npy file: save it with np.save("predictions.npy", predictions).', code: '' });
			}
			const id = await createSubmission(user.id, problem.slug, {
				code: '',
				checkpoint: k,
				needs: checkpoint.needs,
				upload: { name: file.name, data }
			});
			redirect(303, `/submission/${id}`);
		}

		let code = String(form.get('code') ?? '');
		if (file instanceof File && file.size > 0) code = await file.text();
		if (!code.trim()) return fail(400, { message: 'The solution is empty.', code });
		if (new TextEncoder().encode(code).length > MAX_CODE_BYTES) {
			return fail(400, { message: 'The solution is larger than 256 KB.', code });
		}
		const id = await createSubmission(user.id, problem.slug, { code, checkpoint: k, needs: checkpoint.needs });
		redirect(303, `/submission/${id}`);
	}
};
