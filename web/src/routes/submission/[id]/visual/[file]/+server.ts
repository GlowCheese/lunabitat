import { error } from '@sveltejs/kit';
import { sendFile } from '$lib/server/files';
import { requireUser } from '$lib/server/guard';
import { ownsSubmission, submissionFile, visualsDir } from '$lib/server/submissions';
import type { RequestHandler } from './$types';

/** Pictures of a submission's sample tests (F-008), for its owner only. */
export const GET: RequestHandler = async ({ params, locals }) => {
	const user = requireUser(locals);
	const id = Number(params.id);
	if (!/^t\d+-\d+-\d+\.png$/.test(params.file) || !(await ownsSubmission(id, user.id))) error(404, 'Not found');
	const data = await submissionFile(id, params.file);
	if (!data) return sendFile(visualsDir(id), params.file); // judged before D-010
	return new Response(new Uint8Array(data), {
		headers: { 'content-type': 'image/png', 'cache-control': 'private, max-age=3600' }
	});
};
