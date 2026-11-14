import { fail, redirect } from '@sveltejs/kit';
import { checkCredentials, createSession, setSessionCookie } from '$lib/server/auth';
import type { Actions, PageServerLoad } from './$types';

/** Only same-site paths, so the login page cannot be used to bounce somewhere else. */
const safeNext = (next: string | null) => (next && next.startsWith('/') && !next.startsWith('//') ? next : '/');

export const load: PageServerLoad = async ({ locals, url }) => {
	if (locals.user) redirect(303, safeNext(url.searchParams.get('next')));
};

export const actions: Actions = {
	default: async ({ request, cookies, url }) => {
		const form = await request.formData();
		const username = String(form.get('username') ?? '').trim();
		const password = String(form.get('password') ?? '');
		const user = username && password ? await checkCredentials(username, password) : null;
		if (!user) return fail(400, { username, message: 'Invalid username or password.' });
		const { token, expires } = await createSession(user.id);
		setSessionCookie(cookies, url, token, expires);
		redirect(303, safeNext(url.searchParams.get('next')));
	}
};
