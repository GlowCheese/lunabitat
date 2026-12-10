// @ts-check
// The judging worker (D-010), shared by the web app (in-process on the Pi) and by
// scripts/worker.js (the desktop and the laptop). Plain JavaScript, so the standalone worker
// runs without a build step. It must not import anything from SvelteKit.
//
// How a machine takes a submission:
// - It waits on the `lunabitat_jobs` channel (the database notifies on every new or requeued
//   submission), and also looks every SWEEP_MS in case a notification was missed or a lease ran out.
// - A claim is one UPDATE … FOR UPDATE SKIP LOCKED: exactly one machine wins. The claim sets a
//   random `attempt` and a lease. Heartbeats extend the lease; when they stop (the machine died),
//   the lease runs out and any machine may claim it again.
// - Every later write names the attempt, so a machine that lost its claim cannot overwrite the
//   result of the machine that took over.
// - A machine only claims while it runs the same git commit as the Pi (`settings.commit`):
//   problems and the judge must be the same everywhere.
import { spawn } from 'node:child_process';
import { randomUUID } from 'node:crypto';
import { mkdtemp, readdir, readFile, rm, writeFile } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';

export const CHANNEL = 'lunabitat_jobs';
const LEASE_S = 60;
const HEARTBEAT_MS = 10_000;
const SWEEP_MS = 30_000;
const ERROR_PAUSE_MS = 5_000;
const JUDGE_TIMEOUT_MS = 60 * 60 * 1000; // a first GPU submission on a machine also trains the reference
/** Environment variables a submitted solution must not see. */
const SECRET = /DATABASE|PASSWORD|SECRET|TOKEN|API_KEY|_KEY$|CF_ACCESS/i;
/** The AI providers' keys (D-012): handed to the judge only for `ai` jobs, which run no submitted code. */
const AI_KEYS = ['ANTHROPIC_API_KEY', 'ROUTEAPI_API_KEY', 'OPENROUTER_API_KEY'];

/**
 * @typedef {object} WorkerOptions
 * @property {import('postgres').Sql} sql
 * @property {string} name          shown in the web app; one per machine
 * @property {string[]} caps         what the machine offers, e.g. ['gpu']; a submission's `needs` must be covered
 * @property {string | null} commit  the git commit this machine runs
 * @property {string} python         the Python that runs judge.py
 * @property {string} root           the repository root (judge/ and problems/)
 * @property {number} [delayS]       only claim submissions older than this, unless they need one of this machine's
 *                                   caps (the desktop takes GPU work at once but leaves CPU work to the laptop)
 * @property {number} [maxLoad]      1-minute load per CPU above which only GPU jobs are claimed (timings would suffer)
 * @property {(commit: string) => Promise<void>} [follow]  called when the Pi runs another commit; may exit the process
 * @property {(message: string) => void} [log]
 */

/** Start judging; resolves to a handle whose stop() releases the submission in progress. */
export function startWorker(/** @type {WorkerOptions} */ opts) {
	const { sql, name, caps, python, root } = opts;
	const delayS = opts.delayS ?? 0;
	const maxLoad = opts.maxLoad ?? Infinity;
	const log = opts.log ?? ((/** @type {string} */ m) => console.log(`[worker ${name}] ${m}`));
	const judge = path.join(root, 'judge', 'judge.py');
	for (const c of caps) if (!/^[a-z0-9_-]+$/.test(c)) throw new Error(`bad capability: ${c}`);
	const capsArray = `{${caps.join(',')}}`; // a text[] literal: no driver-specific array handling

	let stopping = false;
	/** @type {null | (() => void)} */
	let wake = null;
	let notified = false;
	/** @type {null | { id: number, attempt: string, child: import('node:child_process').ChildProcess | null, lost: boolean }} */
	let current = null;

	const poke = () => {
		notified = true;
		if (wake) wake();
	};
	/** Sleep until `ms` passes or a notification arrives. */
	const nap = (/** @type {number} */ ms) =>
		new Promise((resolve) => {
			const t = setTimeout(done, ms);
			function done() {
				clearTimeout(t);
				wake = null;
				resolve(undefined);
			}
			wake = done;
		});
	const pause = (/** @type {number} */ ms) => new Promise((r) => setTimeout(r, ms));

	async function report() {
		await sql`
			insert into workers (name, caps, commit, busy_with, last_seen)
			values (${name}, ${capsArray}::text[], ${opts.commit}, ${current?.id ?? null}, now())
			on conflict (name) do update set
				caps = excluded.caps, commit = excluded.commit, busy_with = excluded.busy_with, last_seen = now()`;
	}

	async function deployed() {
		const [row] = await sql`select value from settings where key = 'commit'`;
		return row ? String(row.value) : null;
	}

	function quiet() {
		return os.loadavg()[0] / Math.max(1, os.cpus().length) < maxLoad;
	}

	async function claim() {
		const attempt = randomUUID();
		const onlyGpu = !quiet(); // busy: leave ordinary submissions to the other machines
		const [job] = await sql`
			update submissions set
				verdict = 'RUNNING', worker = ${name}, attempt = ${attempt},
				lease_until = now() + make_interval(secs => ${LEASE_S})
			where id = (
				select id from submissions
				where (verdict = 'QUEUED' or (verdict = 'RUNNING' and (lease_until is null or lease_until < now())))
					and needs <@ ${capsArray}::text[]
					and (needs && ${capsArray}::text[] or created_at <= now() - make_interval(secs => ${delayS}))
					and ${opts.commit} = (select value from settings where key = 'commit')
					${onlyGpu ? sql`and 'gpu' = any(needs)` : sql``}
				order by id
				for update skip locked
				limit 1
			)
			returning id, slug, code, checkpoint, upload, needs, grader, variant`;
		if (!job) return null;
		return {
			id: Number(job.id),
			slug: String(job.slug),
			code: String(job.code),
			checkpoint: Number(job.checkpoint ?? 0),
			/** @type {string[]} */
			needs: job.needs ?? [],
			/** @type {string | null} the model a written answer is graded by (D-012) */
			grader: job.grader ?? null,
			/** @type {number | null} the variant of the problem it answers (F-011) */
			variant: job.variant ?? null,
			/** @type {Buffer | null} a predictions file (D-011) instead of code */
			upload: job.upload ?? null,
			attempt
		};
	}

	async function heartbeat() {
		if (!current) return;
		const { id, attempt } = current;
		const rows = await sql`
			update submissions set lease_until = now() + make_interval(secs => ${LEASE_S})
			where id = ${id} and attempt = ${attempt} returning id`;
		if (!rows.length && current?.id === id) {
			log(`lost submission ${id} to another machine; stopping it here`);
			current.lost = true;
			kill(current.child);
		}
		await report();
	}

	/**
	 * Why an `ai` job may not be graded now (D-012): no monthly cap set on this machine, or the cap
	 * reached by this month's gradings on every machine. Null when it may.
	 * @returns {Promise<Record<string, any> | null>}
	 */
	async function aiRefusal() {
		const cap = Number(process.env.AI_MONTHLY_BUDGET_USD);
		if (!(cap > 0)) {
			return { verdict: 'JUDGE_ERROR', detail: `AI grading is off on ${name}: AI_MONTHLY_BUDGET_USD is not set.` };
		}
		const [row] = await sql`
			select coalesce(sum(cost_usd), 0) as spent from ai_usage where created_at >= date_trunc('month', now())`;
		const spent = Number(row.spent);
		if (spent < cap) return null;
		return {
			verdict: 'JUDGE_ERROR',
			detail: `This month's AI budget (${cap} USD) is used up: ${spent.toFixed(2)} USD spent. Grading resumes next month, or raise AI_MONTHLY_BUDGET_USD.`
		};
	}

	async function judgeOne(/** @type {{ id: number, slug: string, code: string, checkpoint: number, needs: string[], grader: string | null, variant: number | null, upload: Buffer | null, attempt: string }} */ job) {
		current = { id: job.id, attempt: job.attempt, child: null, lost: false };
		const beat = setInterval(() => heartbeat().catch((e) => log(`heartbeat failed: ${e}`)), HEARTBEAT_MS);
		const dir = await mkdtemp(path.join(os.tmpdir(), 'luna-sub-'));
		try {
			await report();
			log(`judging ${job.id} (${job.slug}${job.checkpoint ? ` checkpoint ${job.checkpoint}` : ''})`);
			const ai = job.needs.includes('ai');
			const file = path.join(dir, job.upload ? 'predictions.npy' : ai ? 'answer.md' : 'solution.py');
			const pictures = path.join(dir, 'pictures');
			await writeFile(file, job.upload ?? job.code);
			const result = (ai && (await aiRefusal())) || (await runJudge(file, job.slug, job.checkpoint, pictures, ai, job.grader, job.variant));
			if (stopping || current.lost) return;
			/** @type {{ name: string, data: Buffer }[]} */
			const files = [];
			for (const f of await readdir(pictures).catch(() => [])) {
				if (/^t\d+-\d+-\d+\.png$/.test(f)) files.push({ name: f, data: await readFile(path.join(pictures, f)) });
			}
			const saved = await sql.begin(async (tx) => {
				const rows = await tx`
					update submissions set
						verdict = ${String(result.verdict ?? 'JUDGE_ERROR')},
						n_tests = ${result.n_tests ?? null},
						failed_test = ${result.failed_test ?? null},
						max_time = ${result.max_time ?? null},
						detail = ${result.detail ?? null},
						tests = ${result.tests ? tx.json(result.tests) : null},
						score = ${result.score ? tx.json(result.score) : null},
						visuals = ${result.visuals ? tx.json(result.visuals) : null},
						feedback = ${result.feedback ? tx.json(result.feedback) : null},
						attempt = null, lease_until = null
					where id = ${job.id} and attempt = ${job.attempt}
					returning id`;
				if (!rows.length) return false;
				if (result.ai) {
					const u = result.ai;
					await tx`
						insert into ai_usage (submission_id, worker, provider, model, prompt_tokens, completion_tokens, cost_usd)
						values (${job.id}, ${name}, ${u.provider ?? null}, ${u.model ?? null}, ${u.usage?.prompt_tokens ?? null},
							${u.usage?.completion_tokens ?? null}, ${u.cost_usd ?? null})`;
				}
				await tx`delete from submission_files where submission_id = ${job.id}`;
				for (const f of files) {
					await tx`insert into submission_files (submission_id, name, data) values (${job.id}, ${f.name}, ${f.data})`;
				}
				return true;
			});
			log(saved ? `${job.id}: ${result.verdict}` : `${job.id}: result dropped, another machine holds it now`);
		} finally {
			clearInterval(beat);
			current = null;
			await rm(dir, { recursive: true, force: true });
			await report().catch(() => {});
		}
	}

	/** @returns {Promise<Record<string, any>>} */
	function runJudge(/** @type {string} */ file, /** @type {string} */ slug, /** @type {number} */ checkpoint, /** @type {string} */ pictures, ai = false, /** @type {string | null} */ grader = null, /** @type {number | null} */ variant = null) {
		return new Promise((resolve) => {
			const env = Object.fromEntries(Object.entries(process.env).filter(([k]) => !SECRET.test(k)));
			// An `ai` job grades text and runs no submitted code (judge.py refuses `ai` on any other kind).
			if (ai) for (const k of AI_KEYS) if (process.env[k]) env[k] = process.env[k];
			if (ai && grader) env.AI_GRADER = grader; // the model the learner picked
			// detached: its own process group, so killing the group also kills the solution it runs.
			const args = [judge, 'run', slug, file, '--checkpoint', String(checkpoint), '--artifacts', pictures];
			if (variant !== null) args.push('--variant', String(variant));
			const child = spawn(python, args, { cwd: root, detached: true, env });
			if (current) current.child = child;
			/** @type {Buffer[]} */ const out = [];
			/** @type {Buffer[]} */ const err = [];
			child.stdout.on('data', (d) => out.push(d));
			child.stderr.on('data', (d) => err.push(d));
			const timer = setTimeout(() => kill(child), JUDGE_TIMEOUT_MS);
			let settled = false;
			const done = (/** @type {unknown} */ error) => {
				if (settled) return;
				settled = true;
				clearTimeout(timer);
				const stdout = Buffer.concat(out).toString('utf8');
				const stderr = Buffer.concat(err).toString('utf8');
				if (!error) {
					try {
						resolve(JSON.parse(stdout));
						return;
					} catch {
						// fall through to a judge error
					}
				}
				resolve({ verdict: 'JUDGE_ERROR', detail: (stderr || String(error ?? '')).slice(-4000) });
			};
			child.on('error', done);
			child.on('close', (code, signal) => done(code === 0 ? null : `judge exited with ${signal ?? `code ${code}`}`));
		});
	}

	function kill(/** @type {import('node:child_process').ChildProcess | null | undefined} */ child) {
		if (!child?.pid) return;
		try {
			process.kill(-child.pid, 'SIGKILL');
		} catch {
			// already gone
		}
	}

	async function loop() {
		const listener = await sql.listen(CHANNEL, poke);
		log(`ready: caps [${caps.join(', ')}], delay ${delayS}s, commit ${opts.commit?.slice(0, 7) ?? 'unknown'}`);
		while (!stopping) {
			try {
				await report();
				const want = await deployed();
				if (want && want !== opts.commit) {
					if (opts.follow) {
						log(`the Pi runs ${want.slice(0, 7)}; updating`);
						await opts.follow(want); // normally restarts the process
					}
					await nap(SWEEP_MS);
					continue;
				}
				let job = await claim();
				if (!job && notified && delayS > 0) {
					await pause(delayS * 1000 + 500); // the other machines' turn first
					job = await claim();
				}
				notified = false;
				if (job) await judgeOne(job);
				else await nap(SWEEP_MS);
			} catch (e) {
				if (stopping) break;
				const message = e instanceof Error ? e.message : String(e);
				const hint = /relation "(workers|settings|submission_files)" does not exist/.test(message)
					? ' (this database lacks migration 003: run pnpm migrate against it)'
					: '';
				log(`error: ${message}${hint}`);
				await pause(ERROR_PAUSE_MS);
			}
		}
		await listener.unlisten().catch(() => {});
	}

	const running = loop();

	return {
		/** Stop taking work; the submission in progress goes back to the queue for another machine. */
		async stop() {
			stopping = true;
			if (wake) wake();
			const job = current;
			if (job) {
				kill(job.child);
				await sql`
					update submissions set verdict = 'QUEUED', worker = null, attempt = null, lease_until = null
					where id = ${job.id} and attempt = ${job.attempt}`.catch(() => {});
			}
			await sql`update workers set busy_with = null, last_seen = now() - interval '1 hour' where name = ${name}`.catch(() => {});
			await running.catch(() => {});
		}
	};
}

/**
 * The git commit checked out in `root`, or null.
 * @param {string} root
 * @returns {Promise<string | null>}
 */
export async function gitCommit(root) {
	return new Promise((resolve) => {
		const child = spawn('git', ['rev-parse', 'HEAD'], { cwd: root });
		/** @type {Buffer[]} */ const out = [];
		child.stdout.on('data', (d) => out.push(d));
		child.on('error', () => resolve(null));
		child.on('close', (code) => resolve(code === 0 ? Buffer.concat(out).toString().trim() || null : null));
	});
}
