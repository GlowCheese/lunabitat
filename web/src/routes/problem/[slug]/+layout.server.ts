import { error } from '@sveltejs/kit';
import { requireUser } from '$lib/server/guard';
import { getProblem, summary } from '$lib/server/problems';
import type { LayoutServerLoad } from './$types';

export const load: LayoutServerLoad = async ({ params, locals }) => {
	requireUser(locals);
	const problem = await getProblem(params.slug);
	if (!problem) error(404, 'Problem not found');
	return { problem: summary(problem) };
};
