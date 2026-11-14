import { redirect, type Handle, type ServerInit } from '@sveltejs/kit';
import { SESSION_COOKIE, clearSessionCookie, setSessionCookie, validateSession } from '$lib/server/auth';
import { resumePending } from '$lib/server/submissions';

export const init: ServerInit = async () => {
	await resumePending();
};

const PUBLIC_PATHS = new Set(['/login']);

// F-006 option A: every page needs a signed-in user.
export const handle: Handle = async ({ event, resolve }) => {
	const token = event.cookies.get(SESSION_COOKIE);
	event.locals.user = null;
	if (token) {
		const session = await validateSession(token);
		if (session) {
			event.locals.user = session.user;
			setSessionCookie(event.cookies, event.url, token, session.expires);
		} else {
			clearSessionCookie(event.cookies, event.url);
		}
	}

	if (!event.locals.user && !PUBLIC_PATHS.has(event.url.pathname)) {
		const next = event.url.pathname + event.url.search;
		redirect(303, next === '/' ? '/login' : `/login?next=${encodeURIComponent(next)}`);
	}
	return resolve(event);
};
