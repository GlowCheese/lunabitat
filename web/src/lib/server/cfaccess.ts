/**
 * Cloudflare Access check (D-007). Access sits in front of the tunnel and adds a signed JWT to every
 * request it lets through; checking it here means a request that somehow skipped Access (another
 * hostname pointed at this port, a misconfigured tunnel) is refused anyway.
 * Enabled when CF_ACCESS_TEAM_DOMAIN and CF_ACCESS_AUD are set (production only).
 */
import { createPublicKey, verify, type JsonWebKey, type KeyObject } from 'node:crypto';
import { env } from '$env/dynamic/private';

const CERTS_TTL_MS = 60 * 60 * 1000;
const CLOCK_SKEW_S = 60;

let cache: { at: number; keys: Map<string, KeyObject> } | null = null;

export function accessEnabled(): boolean {
	return Boolean(env.CF_ACCESS_TEAM_DOMAIN && env.CF_ACCESS_AUD);
}

const team = () => env.CF_ACCESS_TEAM_DOMAIN!.replace(/^https?:\/\//, '').replace(/\/+$/, '');

async function signingKeys(refresh = false): Promise<Map<string, KeyObject>> {
	if (cache && !refresh && Date.now() - cache.at < CERTS_TTL_MS) return cache.keys;
	const res = await fetch(`https://${team()}/cdn-cgi/access/certs`);
	if (!res.ok) throw new Error(`Cloudflare Access certs: HTTP ${res.status}`);
	const body = (await res.json()) as { keys: (JsonWebKey & { kid: string })[] };
	const keys = new Map(body.keys.map((jwk) => [jwk.kid, createPublicKey({ key: jwk, format: 'jwk' })]));
	cache = { at: Date.now(), keys };
	return keys;
}

const decode = (part: string) => JSON.parse(Buffer.from(part, 'base64url').toString('utf8'));

/** True if `token` is a valid, unexpired Access JWT for this application. */
export async function verifyAccessToken(token: string): Promise<boolean> {
	const [h, p, s] = token.split('.');
	if (!h || !p || !s) return false;
	let header: { alg?: string; kid?: string };
	let payload: { aud?: string | string[]; iss?: string; exp?: number; nbf?: number };
	try {
		header = decode(h);
		payload = decode(p);
	} catch {
		return false;
	}
	if (header.alg !== 'RS256' || !header.kid) return false;

	let key = (await signingKeys()).get(header.kid);
	if (!key) key = (await signingKeys(true)).get(header.kid); // keys rotate
	if (!key || !verify('RSA-SHA256', Buffer.from(`${h}.${p}`), key, Buffer.from(s, 'base64url'))) return false;

	const now = Date.now() / 1000;
	const aud = Array.isArray(payload.aud) ? payload.aud : [payload.aud];
	return (
		aud.includes(env.CF_ACCESS_AUD) &&
		payload.iss === `https://${team()}` &&
		typeof payload.exp === 'number' &&
		payload.exp > now - CLOCK_SKEW_S &&
		(payload.nbf ?? 0) <= now + CLOCK_SKEW_S
	);
}
