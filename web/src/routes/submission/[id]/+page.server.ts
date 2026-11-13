import { error } from '@sveltejs/kit';
import { getProblem } from '$lib/server/problems';
import { getSubmission } from '$lib/server/submissions';
import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async ({ params }) => {
	const found = await getSubmission(Number(params.id));
	if (!found) error(404, 'Submission not found');
	const problem = await getProblem(found.submission.slug);
	return { ...found, title: problem?.title ?? found.submission.slug };
};
