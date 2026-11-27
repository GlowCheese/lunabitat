// Checks one-step problems through a running dev web, as the dev test account (AUTHORING.md, step 4):
// the problem page renders and draws its samples, the reference solution submitted on the Submit page
// is judged AC, and the first wrong/ solution is not. It writes submissions into lunabitat_dev only.
//
// Usage, from the repository root, with the dev server up (`pnpm dev`, or `web-dev` in .claude/launch.json):
//   node --env-file=web/.env web/scripts/e2e-problems.mjs http://localhost:5173 . <slug> [<slug> ...]
// web/.env holds DEV_TEST_USER and DEV_TEST_PASSWORD; the password is read here and never printed.
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import path from 'node:path';

const [base, repo, ...slugs] = process.argv.slice(2);
if (!base || !repo || !slugs.length) throw new Error('usage: e2e-problems.mjs <base url> <repo> <slug> [...]');
const user = process.env.DEV_TEST_USER;
const pass = process.env.DEV_TEST_PASSWORD;
if (!user || !pass) throw new Error('DEV_TEST_USER / DEV_TEST_PASSWORD missing');
let cookie = '';
let failures = 0;

function check(ok, what) {
	console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}`);
	if (!ok) failures += 1;
}

async function req(method, url, body) {
	const res = await fetch(new URL(url, base), {
		method,
		redirect: 'manual',
		headers: { cookie, origin: base, accept: 'text/html', ...(body && !(body instanceof FormData) ? { 'content-type': 'application/x-www-form-urlencoded' } : {}) },
		body: body instanceof FormData ? body : body ? new URLSearchParams(body) : undefined
	});
	const set = res.headers.get('set-cookie');
	if (set) cookie = set.split(';')[0];
	return { status: res.status, location: res.headers.get('location'), text: method === 'GET' || res.status >= 400 ? await res.text() : '' };
}

const text = (html) => html.replace(/<script[\s\S]*?<\/script>/g, '').replace(/<style[\s\S]*?<\/style>/g, '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');

/** Submit code and wait for the verdict line of its submission page. */
async function judge(slug, code, timeoutS = 600) {
	const f = new FormData();
	f.set('code', code);
	const r = await req('POST', `/problem/${slug}/submit`, f);
	if (r.status !== 303 || !r.location?.startsWith('/submission/')) return `submit refused (${r.status})`;
	const t0 = Date.now();
	while (Date.now() - t0 < timeoutS * 1000) {
		const t = text((await req('GET', r.location)).text);
		const line = /Submission #\d+ .*?(In queue|Running|Accepted|Wrong answer|Time limit exceeded|Runtime error|Memory limit exceeded|Judge error)[^·]*(· \d+%)?/.exec(t);
		if (line && !/In queue|Running/.test(line[1])) return `${line[1]}${line[2] ? ` ${line[2]}` : ''} (${r.location})`;
		await new Promise((ok) => setTimeout(ok, 2000));
	}
	return 'timed out';
}

const login = await req('POST', '/login', { username: user, password: pass });
check(login.status === 303 && cookie.startsWith('session='), `log in (${login.status})`);

for (const slug of slugs) {
	const dir = path.join(repo, 'problems', slug);
	// The samples stream in after the first bytes; the full response holds them once drawn.
	const page = await req('GET', `/problem/${slug}`);
	const t = text(page.text);
	check(page.status === 200 && !/could not be drawn|could not draw/.test(t), `${slug}: problem page and samples (${page.status})`);
	const verdict = await judge(slug, readFileSync(path.join(dir, 'ref.py'), 'utf8'));
	check(verdict.startsWith('Accepted'), `${slug}: reference → ${verdict}`);
	const wrongDir = path.join(dir, 'wrong');
	const wrong = existsSync(wrongDir) ? readdirSync(wrongDir).filter((f) => f.endsWith('.py')).sort()[0] : undefined;
	if (wrong) {
		const v = await judge(slug, readFileSync(path.join(wrongDir, wrong), 'utf8'));
		const want = { wa: 'Wrong answer', tle: 'Time limit exceeded', rte: 'Runtime error', mle: 'Memory limit exceeded' }[wrong.split('_')[0]];
		check(want ? v.startsWith(want) : !v.startsWith('Accepted'), `${slug}: ${wrong} → ${v}`);
	}
}

console.log(failures ? `${failures} check(s) failed` : 'all checks passed');
process.exit(failures ? 1 : 0);
