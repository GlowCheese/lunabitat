// End-to-end walk of multi-step problems (D-014) through a running dev web, as the dev test
// account: for each problem, start an attempt, submit every checkpoint's reference in order and
// wait for Accepted, check that the attempt ends Accepted, then read every page of it and every
// checkpoint's sample (formulas render, no KaTeX error, nothing locked once finished). GPU
// checkpoints need the dev web to judge with LUNABITAT_WORKER_CAPS=gpu (`web-dev` does). An answer
// checkpoint (D-018) gets the reference's values for the attempt's variant (`judge.py answer-ref`),
// typed into the form's boxes.
// It writes attempts and submissions into lunabitat_dev only.
//
// Usage, from the repository root, with the dev server up (`pnpm dev`, or `web-dev` in .claude/launch.json):
//   node --env-file=web/.env web/scripts/e2e-attempt-refs.mjs http://localhost:5173 . <slug> [<slug> ...]
// web/.env holds DEV_TEST_USER and DEV_TEST_PASSWORD; the password is read here and never printed.
import { execFileSync } from 'node:child_process';
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import path from 'node:path';

const [base, repo, ...slugs] = process.argv.slice(2);
if (!base || !repo || !slugs.length) throw new Error('usage: e2e-attempt-refs.mjs <base url> <repo> <slug> [...]');
const user = process.env.DEV_TEST_USER;
const pass = process.env.DEV_TEST_PASSWORD;
if (!user || !pass) throw new Error('DEV_TEST_USER / DEV_TEST_PASSWORD missing');
let cookie = '';
let failures = 0;

function check(ok, what) {
	console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}`);
	if (!ok) failures += 1;
	return ok;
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

/** Dollar signs left in the page outside code and formulas: a formula that did not render. */
const strayDollars = (html) =>
	(html
		.replace(/<script[\s\S]*?<\/script>/g, '')
		.replace(/<annotation[\s\S]*?<\/annotation>/g, '')
		.replace(/<pre[\s\S]*?<\/pre>/g, '')
		.replace(/<code[\s\S]*?<\/code>/g, '')
		.replace(/<textarea[\s\S]*?<\/textarea>/g, '')
		.match(/(?<!\\)\$/g) ?? []).length;

async function submit(attemptUrl, code, checkpoint, fields = null) {
	const f = new FormData();
	if (fields) {
		// The answer form's boxes: f:name, f:name:i, f:name:i:j (web/src/lib/server/answer.ts).
		for (const [name, v] of Object.entries(fields)) {
			if (!Array.isArray(v)) f.set(`f:${name}`, v);
			else v.forEach((row, i) => (Array.isArray(row) ? row.forEach((c, j) => f.set(`f:${name}:${i}:${j}`, c)) : f.set(`f:${name}:${i}`, row)));
		}
	} else f.set('code', code);
	f.set('checkpoint', String(checkpoint));
	return req('POST', `${attemptUrl}?/submit`, f);
}

/** ref.py's values for an answer checkpoint and variant, as the form sends them. */
function answerRef(slug, k, variant) {
	const args = ['run', path.join(repo, 'judge', 'judge.py'), 'answer-ref', slug, '--checkpoint', String(k), ...(variant === null ? [] : ['--variant', String(variant)])];
	return JSON.parse(execFileSync('uv', args, { cwd: repo, encoding: 'utf8' })).fields;
}

async function waitResult(url, timeoutS) {
	const t0 = Date.now();
	while (Date.now() - t0 < timeoutS * 1000) {
		const r = await req('GET', url);
		const t = text(r.text);
		if (!/In queue|Running/.test(t.split('Submission #')[1] ?? t)) return t;
		await new Promise((ok) => setTimeout(ok, 5000));
	}
	return 'TIMEOUT';
}

const login = await req('POST', '/login', { username: user, password: pass });
check(login.status === 303 && cookie.startsWith('session='), `log in (${login.status})`);

for (const slug of slugs) {
	const dir = path.join(repo, 'problems', slug, 'checkpoints');
	const steps = readdirSync(dir).filter((d) => existsSync(path.join(dir, d, 'checkpoint.md'))).sort();

	// Finish any attempt left open by an earlier run.
	let r = await req('GET', `/problem/${slug}/attempt`);
	if (r.status === 303 && /attempt\/\d+/.test(r.location ?? '')) await req('POST', `${r.location.split('?')[0]}?/finish`, {});

	r = await req('GET', `/problem/${slug}`);
	check(r.status === 200 && /Start an attempt/.test(text(r.text)), `${slug}: overview offers "Start an attempt"`);
	check(!/katex-error/.test(r.text) && strayDollars(r.text) === 0, `${slug}: overview formulas render`);

	r = await req('POST', `/problem/${slug}/attempt?/start`, {});
	if (!check(r.status === 303 && /attempt\/\d+$/.test(r.location ?? ''), `${slug}: start an attempt → ${r.location}`)) continue;
	const A = r.location;
	const head = text((await req('GET', A)).text);
	const variant = /variant (\d+) of \d+/.exec(head) ? Number(/variant (\d+) of \d+/.exec(head)[1]) - 1 : null;
	if (variant !== null) console.log(`     ${slug}: variant ${variant + 1}`);

	for (const [k, step] of steps.entries()) {
		const isAnswer = /^kind:\s*answer\s*$/m.test(readFileSync(path.join(dir, step, 'checkpoint.md'), 'utf8'));
		const refFile = existsSync(path.join(dir, step, 'ref.py')) ? 'ref.py' : 'ref.md'; // ref.md: a text checkpoint (D-012)
		const code = readFileSync(path.join(dir, step, refFile), 'utf8');
		const t0 = Date.now();
		r = await submit(A, code, k, isAnswer ? answerRef(slug, k, variant) : null);
		if (!check(r.status === 303, `${slug}: submit the reference to checkpoint ${k + 1} (${r.status})`)) break;
		const t = await waitResult(`${A}${r.location}`, 3600);
		const verdict = /Accepted( · \d+%)?/.exec(t)?.[0] ?? t.slice(t.indexOf('Submission #'), t.indexOf('Submission #') + 120);
		if (!check(/Accepted/.test(t), `${slug}: checkpoint ${k + 1} (${step}) → ${verdict.trim()} in ${Math.round((Date.now() - t0) / 1000)} s`)) break;
	}

	r = await req('GET', A);
	let t = text(r.text);
	check(/Accepted/.test(t), `${slug}: the attempt ends Accepted`);
	const pages = Number(/page \d+ of (\d+)/.exec(t)?.[1]);
	check(pages >= 3 * steps.length, `${slug}: ${pages} pages`);
	let bad = [];
	for (let p = 1; p <= pages; p++) {
		r = await req('GET', `${A}?p=${p}`);
		if (r.status !== 200 || /katex-error/.test(r.text) || strayDollars(r.text) > 0) bad.push(`${p} (${r.status}, ${strayDollars(r.text)} stray $)`);
	}
	check(!bad.length, `${slug}: every page opens and its formulas render${bad.length ? `; not: ${bad.join(', ')}` : ''}`);

	for (const k of steps.keys()) {
		r = await req('GET', `/problem/${slug}/sample/sample0.npz?c=${k}`);
		check(r.status === 200 || r.status === 404, `${slug}: checkpoint ${k + 1} sample download (${r.status})`);
	}
}

console.log(failures ? `${failures} check(s) failed` : 'all checks passed');
process.exit(failures ? 1 : 0);
