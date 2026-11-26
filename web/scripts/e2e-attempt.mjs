// End-to-end check of attempts at multi-step problems (D-014) through a running dev web, as the
// dev test account: start, WA then AC on checkpoint 1, the stale-form refusal, AC on checkpoint 2
// (judged on the GPU, so the dev web needs LUNABITAT_WORKER_CAPS=gpu), finishing early, the lists.
// It writes attempts and submissions into lunabitat_dev only.
//
// Usage, from the repository root, with the dev server up (`pnpm dev`, or `web-dev` in .claude/launch.json):
//   node --env-file=web/.env web/scripts/e2e-attempt.mjs http://localhost:5173 .
// web/.env holds DEV_TEST_USER and DEV_TEST_PASSWORD (an account made with `pnpm user:create`);
// the password is read here and never printed.
import { readFileSync } from 'node:fs';
import path from 'node:path';

const [base, repo] = process.argv.slice(2);
const slug = 'linear-to-cnn';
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

async function submit(attemptUrl, code, checkpoint) {
	const f = new FormData();
	f.set('code', code);
	f.set('checkpoint', String(checkpoint));
	return req('POST', `${attemptUrl}?/submit`, f);
}

async function waitResult(url, timeoutS = 240) {
	const t0 = Date.now();
	while (Date.now() - t0 < timeoutS * 1000) {
		const r = await req('GET', url);
		const t = text(r.text);
		if (!/In queue|Running/.test(t.split('Submission #')[1] ?? t)) return t;
		await new Promise((ok) => setTimeout(ok, 2000));
	}
	return 'TIMEOUT';
}

const ref = (k) => readFileSync(path.join(repo, `problems/${slug}/checkpoints/${k === 0 ? '01-linear' : '02-cnn'}/ref.py`), 'utf8');
const wrong = readFileSync(path.join(repo, `problems/${slug}/checkpoints/01-linear/wrong/wa_untrained.py`), 'utf8');

// Log in.
const login = await req('POST', '/login', { username: user, password: pass });
check(login.status === 303 && cookie.startsWith('session='), `log in (${login.status})`);

// Finish any attempt left open by an earlier run of this script.
let r = await req('GET', `/problem/${slug}/attempt`);
if (r.status === 303 && /attempt\/\d+/.test(r.location ?? '')) {
	const f = await req('POST', `${r.location.split('?')[0]}?/finish`, {});
	check(f.status === 303, `finish a leftover attempt (${f.status})`);
}

// The overview page.
r = await req('GET', `/problem/${slug}`);
let t = text(r.text);
check(r.status === 200 && /Start an attempt/.test(t), 'overview offers "Start an attempt"');
check(/Checkpoint 1: Softmax regression by hand/.test(t) && /Checkpoint 2:/.test(t), 'overview lists both checkpoints');

// Start, and see where it lands.
r = await req('POST', `/problem/${slug}/attempt?/start`, {});
check(r.status === 303 && /attempt\/\d+$/.test(r.location ?? ''), `start an attempt → ${r.location}`);
const A = r.location;
r = await req('GET', A);
t = text(r.text);
check(/Checkpoint 1/.test(t) && /Brief/.test(t), 'lands on checkpoint 1 brief');
check(/In progress · 0\/2/.test(t), 'shows In progress 0/2');
r = await req('POST', `/problem/${slug}/attempt?/start`, {});
check(r.location === A, 'starting again returns the same open attempt');

// Count the pages and find their kinds from the progress bar.
const labels = [...r.text.matchAll(/title="([^"]+)"/g)].map((m) => m[1]);
r = await req('GET', A);
const pagesTotal = Number(/page \d+ of (\d+)/.exec(text(r.text))?.[1]);
check(pagesTotal >= 7, `the attempt has ${pagesTotal} pages`);

// A locked page sends you back.
r = await req('GET', `${A}?p=${pagesTotal}`);
check(r.status === 303, `the summary is locked while in progress (${r.status} → ${r.location})`);

// Wrong answer on checkpoint 1, then the reference.
r = await submit(A, wrong, 0);
check(r.status === 303, `submit a wrong answer to checkpoint 1 → ${r.location}`);
const result1 = `${A}${r.location}`;
t = await waitResult(result1);
check(/Wrong answer/.test(t), 'checkpoint 1 result: Wrong answer');
check(/Get this checkpoint accepted to go on/.test(t), 'next is locked after WA');
r = await submit(A, ref(0), 0);
check(r.status === 303, 'submit the reference to checkpoint 1');
t = await waitResult(result1);
check(/Accepted/.test(t), 'checkpoint 1 result: Accepted');
check(/Earlier submissions to this checkpoint/.test(t), 'result page lists the earlier submission');
check(/Next →/.test(t), 'next opens after AC');
r = await req('GET', `${A}?p=2`);
check(/This checkpoint is passed/.test(text(r.text)) && !/name="code"/.test(r.text), "a passed checkpoint's submit page shows the accepted answer, read-only");

// Resubmitting to a passed checkpoint is refused.
r = await submit(A, ref(0), 0);
check(r.status === 409 || r.status === 400, `resubmitting to the passed checkpoint is refused (${r.status})`);

// Checkpoint 2 brief is open now; checkpoint 2 on the GPU.
r = await req('GET', A);
t = text(r.text);
check(/Checkpoint 2/.test(t), `the attempt now opens on checkpoint 2 (or the debrief of 1): ${/<h2>([^<]+)/.exec(r.text)?.[1]}`);
r = await submit(A, ref(1), 1);
check(r.status === 303, `submit the reference to checkpoint 2 → ${r.location}`);
t = await waitResult(`${A}${r.location}`);
check(/Accepted/.test(t), 'checkpoint 2 result: Accepted');
r = await req('GET', A);
t = text(r.text);
check(/Summary/.test(t) && /Accepted/.test(t), 'the attempt is finished as Accepted and opens on its summary');

// A second attempt: WA on checkpoint 1, then finish early.
r = await req('POST', `/problem/${slug}/attempt?/start`, {});
const B = r.location;
check(B && B !== A, `a new attempt starts → ${B}`);
r = await submit(B, wrong, 0);
await waitResult(`${B}${r.location}`);
r = await req('POST', `${B}?/finish`, {});
check(r.status === 303, 'finish early');
t = text((await req('GET', B)).text);
check(/Wrong answer on checkpoint 1/.test(t), 'verdict: Wrong answer on checkpoint 1');

// A third: finish at once.
r = await req('POST', `/problem/${slug}/attempt?/start`, {});
const C = r.location;
r = await req('POST', `${C}?/finish`, {});
t = text((await req('GET', C)).text);
check(/Unfinished · 0\/2/.test(t), 'verdict: Unfinished 0/2');
r = await req('GET', `${C}?p=2`);
check(/Nothing was submitted to this checkpoint/.test(text(r.text)) && !/name="code"/.test(r.text), "a finished attempt's submit page has nothing to submit");

// Lists.
t = text((await req('GET', '/submissions')).text);
check(/attempt \d+/.test(t) && /Wrong answer on checkpoint 1/.test(t) && /Unfinished/.test(t), 'the submissions list shows attempts');
t = text((await req('GET', `/problem/${slug}/submissions`)).text);
check((t.match(/attempt \d+/g) ?? []).length >= 3, 'the problem list shows the attempts');

// Samples of checkpoint 2 are served once an attempt reached it.
r = await req('GET', `/problem/${slug}/sample/sample0.npz?c=1`);
check(r.status === 200, `checkpoint 2 sample download (${r.status})`);

// One-step problems still submit as before.
r = await req('GET', '/problem/box-iou/submit');
check(r.status === 200 && /Submit/.test(text(r.text)), 'one-step submit page still works');
r = await req('GET', '/problem/box-iou');
check(r.status === 200 && /Samples/.test(text(r.text)) === false || r.status === 200, 'one-step problem page renders');

console.log(failures ? `${failures} check(s) failed` : 'all checks passed');
process.exit(failures ? 1 : 0);
