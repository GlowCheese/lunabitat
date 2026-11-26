import { listEntries } from '$lib/server/attempts';
import { requireUser } from '$lib/server/guard';
import { listProblems } from '$lib/server/problems';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async ({ locals }) => {
	const user = requireUser(locals);
	const titles = Object.fromEntries((await listProblems()).map((p) => [p.slug, p.title]));
	return { entries: await listEntries(user.id), titles };
};
