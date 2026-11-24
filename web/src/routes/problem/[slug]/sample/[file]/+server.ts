import { error } from '@sveltejs/kit';
import { sendFile } from '$lib/server/files';
import { requireUser } from '$lib/server/guard';
import { getProblem, getSamples } from '$lib/server/problems';
import type { RequestHandler } from './$types';

const NAME = /^(s\d+-\d+-\d+\.png|sample(\d+)\.npz)$/;

/** Pictures of a problem's sample tests and their .npz downloads (F-007). */
export const GET: RequestHandler = async ({ params, locals }) => {
	requireUser(locals);
	const match = NAME.exec(params.file);
	if (!match || !(await getProblem(params.slug))) error(404, 'Not found');
	const { dir } = await getSamples(params.slug);
	// File names stay the same when the problem changes, so revalidate instead of caching blindly.
	const download = match[2] === undefined ? undefined : `${params.slug}-test${Number(match[2]) + 1}.npz`;
	return sendFile(dir, params.file, { download, cache: 'private, no-cache' });
};
