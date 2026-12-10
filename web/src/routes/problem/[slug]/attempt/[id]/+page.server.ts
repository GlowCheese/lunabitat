import { error, fail, redirect } from '@sveltejs/kit';
import { readAnswer } from '$lib/server/answer';
import { attemptPages, finishAttempt, getAttempt, landingPage, pageHtml, rubricHtml, submitToAttempt } from '$lib/server/attempts';
import { requireUser } from '$lib/server/guard';
import { getPage, getProblem, getSamples, needsPage, starterCode, withPage } from '$lib/server/problems';
import { getSubmission, onlineWorkers } from '$lib/server/submissions';
import type { Actions, PageServerLoad } from './$types';

/** The attempt (D-014), the user's own, at a multi-step problem. */
async function load_(slug: string, id: string, userId: number) {
	const listed = await getProblem(slug);
	if (!listed?.checkpoints?.length) error(404, 'Problem not found');
	const found = await getAttempt(Number(id), userId);
	if (!found || found.attempt.slug !== listed.slug) error(404, 'Attempt not found');
	// The attempt's variant (F-011) filled into its pages, and the forms of answer checkpoints (D-018).
	const problem = needsPage(listed) ? withPage(listed, await getPage(listed.slug, found.attempt.variant ?? null)) : listed;
	return { problem, ...found, pages: attemptPages(problem, found.attempt) };
}

export const load: PageServerLoad = async ({ params, locals, url }) => {
	const user = requireUser(locals);
	const { problem, attempt, runs, pages } = await load_(params.slug, params.id, user.id);
	const landing = landingPage(pages, attempt, runs);
	const asked = Number(url.searchParams.get('p'));
	const index = Number.isInteger(asked) && asked >= 1 && asked <= pages.length ? asked - 1 : landing;
	// A page beyond where the attempt has got to opens where the user is instead.
	if (!pages[index].open) redirect(303, `?p=${landing + 1}`);
	const page = pages[index];
	const k = page.checkpoint;
	const c = k >= 0 ? problem.checkpoints![k] : null;
	const here = runs.filter((r) => (r.checkpoint ?? 0) === k);
	const latestId = page.kind === 'result' ? here.at(-1)?.id : undefined;
	const latestFull = latestId ? await getSubmission(latestId, user.id) : null;
	const latest = latestFull?.submission ?? null;
	const pending = latest?.verdict === 'QUEUED' || latest?.verdict === 'RUNNING';
	// Why this checkpoint takes no submission now; its submit page then shows the last one, read-only.
	const closed = attempt.finished ? 'finished' : k < attempt.current ? 'passed' : attempt.pending ? 'pending' : null;
	const shownId = page.kind === 'submit' && closed ? here.at(-1)?.id : undefined;
	const shown = shownId ? await getSubmission(shownId, user.id) : null;
	return {
		attempt,
		pages,
		index,
		html: pageHtml(problem, page),
		step: c ? { index: k, title: c.title, kind: c.kind, entry: c.entry, libraries: c.libraries, time_budget: c.time_budget, needs: c.needs, fields: c.fields } : null,
		starter: page.kind === 'submit' && !closed ? starterCode(problem, k) : null,
		// A text checkpoint shows its rubric where the answer is written (D-012).
		rubric: page.kind === 'submit' && c?.kind === 'text' ? rubricHtml(c.rubric) : null,
		// The answer to grade again, when the grader's verdict on it is in doubt (D-012).
		regrade:
			c?.kind === 'text' && !closed && latest && (latest.verdict === 'WA' || latest.verdict === 'JUDGE_ERROR')
				? (latestFull?.code ?? null)
				: null,
		closed,
		submitted: shown ? { ...shown.submission, code: shown.code, uploadName: shown.uploadName } : null,
		// The samples go with the first brief page of a checkpoint (F-007), where its data is introduced;
		// streamed, as they may be drawn now.
		samples:
			page.kind === 'brief' && page.part === 0
				? getSamples(problem.slug, k)
						.then(({ samples, reference, inputs }) => ({ samples, reference, inputs }))
						.catch((e) => {
							console.error(`samples of ${problem.slug} checkpoint ${k}`, e);
							return null;
						})
				: null,
		latest,
		machines: pending ? await onlineWorkers() : [],
		// Every submission of this checkpoint (result page), or the last one of each (summary).
		runs: page.kind === 'summary' ? problem.checkpoints!.map((_, j) => runs.filter((r) => (r.checkpoint ?? 0) === j).at(-1) ?? null) : [],
		history: page.kind === 'result' ? here : []
	};
};

export const actions: Actions = {
	submit: async ({ params, locals, request }) => {
		const user = requireUser(locals);
		const { problem, attempt, pages } = await load_(params.slug, params.id, user.id);
		const form = await request.formData();
		// The form names its checkpoint: an old tab must not answer the checkpoint the attempt moved on to.
		if (form.get('checkpoint') === null || Number(form.get('checkpoint')) !== attempt.current) {
			return fail(409, { message: `This attempt is on checkpoint ${attempt.current + 1} now.`, code: String(form.get('code') ?? '') });
		}
		const step = problem.checkpoints![attempt.current];
		const answer = await readAnswer(form, step.kind, step.fields);
		if ('message' in answer) return fail(400, answer);
		const res = await submitToAttempt(user.id, attempt, problem, answer);
		if ('refused' in res) return fail(409, { message: res.refused, code: answer.code });
		const result = pages.findIndex((p) => p.kind === 'result' && p.checkpoint === attempt.current);
		redirect(303, `?p=${result + 1}`);
	},
	finish: async ({ params, locals }) => {
		const user = requireUser(locals);
		const { attempt, pages } = await load_(params.slug, params.id, user.id);
		const refused = await finishAttempt(attempt);
		if (refused) return fail(409, { message: refused, code: '' });
		redirect(303, `?p=${pages.length}`);
	}
};
