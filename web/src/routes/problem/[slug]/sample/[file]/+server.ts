import { error } from '@sveltejs/kit';
import { sendFile } from '$lib/server/files';
import { requireUser } from '$lib/server/guard';
import { checkpointCount, getProblem, getSamples } from '$lib/server/problems';
import { furthestCheckpoint } from '$lib/server/attempts';
import type { RequestHandler } from './$types';

const NAME = /^(s\d+-\d+-\d+\.png|sample(\d+)\.npz|inputs\.npz)$/;

/**
 * Pictures of a problem's sample tests and their .npz downloads (F-007); `?c=` picks the
 * checkpoint (D-011), whose files are served only once an attempt of the user's has reached it (D-014).
 */
export const GET: RequestHandler = async ({ params, locals, url }) => {
	const user = requireUser(locals);
	const match = NAME.exec(params.file);
	const problem = await getProblem(params.slug);
	const k = Number(url.searchParams.get('c') ?? 0);
	if (!match || !problem || !Number.isInteger(k) || k < 0 || k >= checkpointCount(problem)) error(404, 'Not found');
	if (k > 0 && k > (await furthestCheckpoint(user.id, problem.slug))) error(404, 'Not found');
	const { dir } = await getSamples(params.slug, k);
	const step = problem.checkpoints?.length ? `-c${k + 1}` : '';
	const download =
		params.file === 'inputs.npz'
			? `${params.slug}${step}-inputs.npz`
			: match[2] === undefined
				? undefined
				: `${params.slug}${step}-test${Number(match[2]) + 1}.npz`;
	// File names stay the same when the problem changes, so revalidate instead of caching blindly.
	return sendFile(dir, params.file, { download, cache: 'private, no-cache' });
};
