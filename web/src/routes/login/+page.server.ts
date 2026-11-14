import { fail, redirect } from '@sveltejs/kit';
import { checkCredentials, createSession, setSessionCookie } from '$lib/server/auth';
import { blockedFor, clearFailures, recordFailure } from '$lib/server/ratelimit';
import type { Actions, PageServerLoad } from './$types';

/** Only same-site paths, so the login page cannot be used to bounce somewhere else. */
const safeNext = (next: string | null) => (next && next.startsWith('/') && !next.startsWith('//') ? next : '/');

export const load: PageServerLoad = async ({ locals, url }) => {
	if (locals.user) redirect(303, safeNext(url.searchParams.get('next')));
};

export const actions: Actions = {
	default: async ({ request, cookies, url, getClientAddress }) => {
		const form = await request.formData();
		const username = String(form.get('username') ?? '').trim();
		const password = String(form.get('password') ?? '');

		// Throttle by client address (behind Cloudflare: ADDRESS_HEADER=cf-connecting-ip).
		let address = 'unknown';
		try {
			address = getClientAddress();
		} catch {
			// ADDRESS_HEADER is set but this request did not come through the tunnel
		}
		const key = `ip:${address}`;
		const wait = blockedFor(key);
		if (wait) {
			return fail(429, { username, message: `Too many failed attempts. Try again in ${wait} minute${wait > 1 ? 's' : ''}.` });
		}

		const user = username && password ? await checkCredentials(username, password) : null;
		if (!user) {
			recordFailure(key);
			return fail(400, { username, message: 'Invalid username or password.' });
		}
		clearFailures(key);
		const { token, expires } = await createSession(user.id);
		setSessionCookie(cookies, url, token, expires);
		redirect(303, safeNext(url.searchParams.get('next')));
	}
};
