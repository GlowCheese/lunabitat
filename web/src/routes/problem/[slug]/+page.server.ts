import { error, fail, redirect } from '@sveltejs/kit';
import { requireUser } from '$lib/server/guard';
import { renderMarkdown } from '$lib/server/markdown';
import { getProblem, listProblems, similarTo, starterCode, summary } from '$lib/server/problems';
import { createSubmission, listSubmissions } from '$lib/server/submissions';
import type { Actions, PageServerLoad } from './$types';

const MAX_CODE_BYTES = 256 * 1024;

export const load: PageServerLoad = async ({ params, locals }) => {
	const user = requireUser(locals);
	const problem = await getProblem(params.slug);
	if (!problem) error(404, 'Problem not found');
	return {
		problem: summary(problem),
		html: renderMarkdown(problem.statement),
		starter: starterCode(problem),
		similar: similarTo(problem, await listProblems()),
		submissions: await listSubmissions(user.id, problem.slug, 10)
	};
};

export const actions: Actions = {
	default: async ({ params, request, locals }) => {
		const user = requireUser(locals);
		const problem = await getProblem(params.slug);
		if (!problem) error(404, 'Problem not found');
		const form = await request.formData();
		const file = form.get('file');
		let code = String(form.get('code') ?? '');
		if (file instanceof File && file.size > 0) code = await file.text();
		if (!code.trim()) return fail(400, { message: 'The solution is empty.', code });
		if (new TextEncoder().encode(code).length > MAX_CODE_BYTES) {
			return fail(400, { message: 'The solution is larger than 256 KB.', code });
		}
		const id = await createSubmission(user.id, problem.slug, code);
		redirect(303, `/submission/${id}`);
	}
};
