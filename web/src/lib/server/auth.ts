import { createHash, randomBytes } from 'node:crypto';
import type { Cookies } from '@sveltejs/kit';
import { db } from './db';
import { verifyPassword } from './password.js';

export type User = { id: number; username: string };

export const SESSION_COOKIE = 'session';
const SESSION_DAYS = 30;
const DAY_MS = 24 * 60 * 60 * 1000;

const hashToken = (token: string) => createHash('sha256').update(token).digest('hex');

export async function checkCredentials(username: string, password: string): Promise<User | null> {
	const [row] = await db()<{ id: number; username: string; password_hash: string }[]>`
		select id, username, password_hash from users where username = ${username}`;
	if (!row || !(await verifyPassword(password, row.password_hash))) return null;
	return { id: row.id, username: row.username };
}

export async function createSession(userId: number): Promise<{ token: string; expires: Date }> {
	const token = randomBytes(32).toString('base64url');
	const expires = new Date(Date.now() + SESSION_DAYS * DAY_MS);
	await db()`insert into sessions (token_hash, user_id, expires_at) values (${hashToken(token)}, ${userId}, ${expires})`;
	return { token, expires };
}

/** The session's user, or null. A session used in its second half is extended. */
export async function validateSession(token: string): Promise<{ user: User; expires: Date } | null> {
	const hash = hashToken(token);
	const [row] = await db()<{ id: number; username: string; expires_at: Date }[]>`
		select u.id, u.username, s.expires_at
		from sessions s join users u on u.id = s.user_id
		where s.token_hash = ${hash} and s.expires_at > now()`;
	if (!row) return null;
	let expires = row.expires_at;
	if (expires.getTime() - Date.now() < (SESSION_DAYS / 2) * DAY_MS) {
		expires = new Date(Date.now() + SESSION_DAYS * DAY_MS);
		await db()`update sessions set expires_at = ${expires} where token_hash = ${hash}`;
	}
	return { user: { id: row.id, username: row.username }, expires };
}

export async function deleteSession(token: string): Promise<void> {
	await db()`delete from sessions where token_hash = ${hashToken(token)} or expires_at < now()`;
}

/** `secure` only over HTTPS: the Pi serves plain HTTP on the LAN, where a secure cookie would never be sent back. */
export function setSessionCookie(cookies: Cookies, url: URL, token: string, expires: Date): void {
	cookies.set(SESSION_COOKIE, token, { path: '/', httpOnly: true, sameSite: 'lax', secure: url.protocol === 'https:', expires });
}

export function clearSessionCookie(cookies: Cookies, url: URL): void {
	cookies.delete(SESSION_COOKIE, { path: '/', secure: url.protocol === 'https:' });
}
