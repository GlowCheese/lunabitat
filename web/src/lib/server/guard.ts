import { redirect } from '@sveltejs/kit';
import type { User } from './auth';

/** The signed-in user. The handle hook already redirects strangers; this narrows the type. */
export function requireUser(locals: App.Locals): User {
	if (!locals.user) redirect(303, '/login');
	return locals.user;
}
