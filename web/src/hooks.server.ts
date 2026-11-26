import { redirect, type Handle, type ServerInit } from '@sveltejs/kit';
import { SESSION_COOKIE, clearSessionCookie, setSessionCookie, validateSession } from '$lib/server/auth';
import { accessEnabled, verifyAccessToken } from '$lib/server/cfaccess';
import { closeDb } from '$lib/server/db';
import { startLocalWorker, stopLocalWorker } from '$lib/server/jobs/local';

export const init: ServerInit = async () => {
	// adapter-node already handles SIGTERM: it stops accepting requests and closes connections,
	// then emits this event. What is left is ours: the submission being judged here goes back to
	// the queue (D-010), then the database pool closes.
	(process as NodeJS.EventEmitter).once('sveltekit:shutdown', async () => {
		await stopLocalWorker();
		await closeDb();
	});
	await startLocalWorker();
};

const PUBLIC_PATHS = new Set(['/login']);

// D-007: in production every request must carry a valid Cloudflare Access token.
// F-006 option A: and every page needs a signed-in user.
export const handle: Handle = async ({ event, resolve }) => {
	if (accessEnabled()) {
		const accessToken = event.request.headers.get('cf-access-jwt-assertion');
		let ok = false;
		try {
			ok = accessToken !== null && (await verifyAccessToken(accessToken));
		} catch (e) {
			console.error('Cloudflare Access check failed', e);
		}
		if (!ok) return new Response('Forbidden: this request did not come through Cloudflare Access.', { status: 403 });
	}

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
