import { requireUser } from '$lib/server/guard';
import { listSubmissions } from '$lib/server/submissions';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async ({ params, locals }) => {
	const user = requireUser(locals);
	return { submissions: await listSubmissions(user.id, params.slug, 200) };
};
