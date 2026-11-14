import { requireUser } from '$lib/server/guard';
import { listProblems } from '$lib/server/problems';
import { listSubmissions } from '$lib/server/submissions';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async ({ locals }) => {
	const user = requireUser(locals);
	const titles = Object.fromEntries((await listProblems()).map((p) => [p.slug, p.title]));
	return { submissions: await listSubmissions(user.id), titles };
};
