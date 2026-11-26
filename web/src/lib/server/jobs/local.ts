import os from 'node:os';
import { env } from '$env/dynamic/private';
import { db } from '../db';
import { PYTHON, ROOT } from '../paths';
import { gitCommit, startWorker } from './core.js';

let worker: { stop(): Promise<void> } | null = null;

/**
 * Publish the commit this web app runs (the machines only judge with the same problems), then
 * judge here too (D-010). By default the Pi waits LUNABITAT_WORKER_DELAY seconds, so a faster
 * machine that is on takes the submission first. LUNABITAT_WORKER=off judges nothing here.
 */
export async function startLocalWorker(): Promise<void> {
	const sql = db();
	const commit = (await gitCommit(ROOT)) ?? 'unknown';
	await sql`
		insert into settings (key, value, updated_at) values ('commit', ${commit}, now())
		on conflict (key) do update set value = excluded.value, updated_at = now()`;
	if (env.LUNABITAT_WORKER === 'off') return;
	worker = startWorker({
		sql,
		name: env.LUNABITAT_WORKER_NAME || os.hostname(),
		caps: (env.LUNABITAT_WORKER_CAPS ?? '').split(',').map((c) => c.trim()).filter(Boolean),
		commit,
		python: PYTHON,
		root: ROOT,
		delayS: Number(env.LUNABITAT_WORKER_DELAY ?? 5)
	});
}

/** On shutdown: the submission in progress goes back to the queue for another machine. */
export async function stopLocalWorker(): Promise<void> {
	await worker?.stop();
	worker = null;
}
