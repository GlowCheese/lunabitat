// A judging machine (D-010): takes submissions from the Pi's database and judges them here.
// Usage: pnpm worker        (as a service: deploy/worker/install.sh)
//
// Settings, in web/.env:
//   DATABASE_URL                the Pi's database, as the lunabitat_worker role
//   LUNABITAT_WORKER_NAME       shown in the web app (default: the host name)
//   LUNABITAT_WORKER_CAPS       what this machine offers, comma-separated, e.g. gpu
//   LUNABITAT_WORKER_DELAY      seconds a submission must wait before this machine takes it (default 0),
//                               except one that needs this machine's caps: the desktop waits so CPU work
//                               goes to the laptop, but takes GPU work at once (D-010)
//   LUNABITAT_WORKER_MAX_LOAD   1-minute load per CPU above which only GPU jobs are taken (default 0.6),
//                               so your own work on this machine does not slow down the timings
//   LUNABITAT_WORKER_FOLLOW     1: when the Pi runs another commit, check it out here and restart
//                               (only in a checkout used for nothing else; install.sh makes one)
import { spawnSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import postgres from 'postgres';
import { gitCommit, startWorker } from '../src/lib/server/jobs/core.js';

const root = path.resolve(import.meta.dirname, '..', '..');
const env = process.env;
if (!env.DATABASE_URL) {
	console.error('DATABASE_URL is not set: see deploy/worker/install.sh.');
	process.exit(1);
}
const venv = path.join(root, '.venv', 'bin', 'python');
const python = env.LUNABITAT_PYTHON ?? (existsSync(venv) ? venv : 'python3');
const name = env.LUNABITAT_WORKER_NAME || os.hostname();
const sql = postgres(env.DATABASE_URL, { max: 3, onnotice: () => {} });
const commit = await gitCommit(root);

/** Check out the Pi's commit, rebuild what depends on it, and exit so systemd restarts the new code. */
async function follow(/** @type {string} */ want) {
	if (env.LUNABITAT_WORKER_FOLLOW !== '1') {
		console.error(`[worker ${name}] the Pi runs ${want.slice(0, 7)}, this checkout ${commit?.slice(0, 7)}: waiting (LUNABITAT_WORKER_FOLLOW is off)`);
		return;
	}
	const r = spawnSync(path.join(root, 'deploy', 'worker', 'update.sh'), [want], { cwd: root, stdio: 'inherit' });
	if (r.status === 0) {
		// Not awaited: shutdown waits for the worker loop, which is waiting for this function.
		setImmediate(() => shutdown(75)); // systemd restarts us on the new commit
	} else {
		console.error(`[worker ${name}] update to ${want.slice(0, 7)} failed; retrying later`);
	}
}

const worker = startWorker({
	sql,
	name,
	caps: (env.LUNABITAT_WORKER_CAPS ?? '').split(',').map((c) => c.trim()).filter(Boolean),
	commit,
	python,
	root,
	delayS: Number(env.LUNABITAT_WORKER_DELAY ?? 0),
	maxLoad: Number(env.LUNABITAT_WORKER_MAX_LOAD ?? 0.6),
	follow
});

let closing = false;
async function shutdown(/** @type {number} */ code) {
	if (closing) return;
	closing = true;
	await worker.stop();
	await sql.end({ timeout: 5 });
	process.exit(code);
}
process.once('SIGTERM', () => shutdown(0));
process.once('SIGINT', () => shutdown(0));
