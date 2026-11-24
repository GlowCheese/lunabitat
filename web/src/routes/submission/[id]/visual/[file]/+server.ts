import { error } from '@sveltejs/kit';
import { sendFile } from '$lib/server/files';
import { requireUser } from '$lib/server/guard';
import { ownsSubmission, visualsDir } from '$lib/server/submissions';
import type { RequestHandler } from './$types';

/** Pictures of a submission's sample tests (F-008), for its owner only. */
export const GET: RequestHandler = async ({ params, locals }) => {
	const user = requireUser(locals);
	const id = Number(params.id);
	if (!/^t\d+-\d+-\d+\.png$/.test(params.file) || !(await ownsSubmission(id, user.id))) error(404, 'Not found');
	return sendFile(visualsDir(id), params.file);
};
