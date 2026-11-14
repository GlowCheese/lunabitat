import { error, redirect } from '@sveltejs/kit';
import { requireUser } from '$lib/server/guard';
import { applyFilters, listProblems, readFilters } from '$lib/server/problems';
import { solvedSlugs } from '$lib/server/submissions';
import type { RequestHandler } from './$types';

export const GET: RequestHandler = async ({ url, locals }) => {
	const user = requireUser(locals);
	const matches = applyFilters(await listProblems(), readFilters(url.searchParams), await solvedSlugs(user.id));
	if (!matches.length) error(404, 'No problem matches these filters.');
	redirect(303, `/problem/${matches[Math.floor(Math.random() * matches.length)].slug}`);
};
