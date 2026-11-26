import { listEntries } from '$lib/server/attempts';
import { requireUser } from '$lib/server/guard';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async ({ params, locals }) => {
	const user = requireUser(locals);
	return { entries: await listEntries(user.id, params.slug, 200) };
};
