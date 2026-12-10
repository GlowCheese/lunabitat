<script lang="ts">
	import { DEFAULT_GRADER, GRADERS } from '$lib/graders';
	import { goto, invalidateAll } from '$app/navigation';
	import AttemptVerdict from '$lib/AttemptVerdict.svelte';
	import RunResult from '$lib/RunResult.svelte';
	import SampleTests from '$lib/SampleTests.svelte';
	import SubmitForm from '$lib/SubmitForm.svelte';
	import AnswerView from '$lib/AnswerView.svelte';
	import Verdict from '$lib/Verdict.svelte';
	import type { PageProps } from './$types';

	let { data, form }: PageProps = $props();

	let a = $derived(data.attempt);
	let page = $derived(data.pages[data.index]);
	// The nearest open pages either side (1-based for ?p=), skipping locked ones: a finished attempt
	// goes from where it stopped straight to its summary.
	let prev = $derived.by(() => {
		for (let i = data.index - 1; i >= 0; i--) if (data.pages[i].open) return i + 1;
		return null;
	});
	let next = $derived.by(() => {
		for (let i = data.index + 1; i < data.pages.length; i++) if (data.pages[i].open) return i + 1;
		return null;
	});
	let base = $derived(`/problem/${data.problem.slug}/attempt/${a.id}`);
	let pending = $derived(data.latest?.verdict === 'QUEUED' || data.latest?.verdict === 'RUNNING');
	let title = $derived(page.kind === 'summary' ? 'Summary' : `Checkpoint ${page.checkpoint + 1}: ${data.problem.checkpoints?.[page.checkpoint]?.title ?? ''}`);
	// The pages grouped by checkpoint, for the progress bar.
	let groups = $derived(
		[...new Set(data.pages.map((p) => p.checkpoint))].map((k) => ({
			k,
			pages: data.pages.map((p, i) => ({ ...p, i })).filter((p) => p.checkpoint === k)
		}))
	);

	// Poll while the submission on the result page is being judged.
	$effect(() => {
		if (!pending) return;
		const timer = setInterval(() => invalidateAll(), 1000);
		return () => clearInterval(timer);
	});

	/** Left and right arrows turn the pages, unless the user is typing. */
	function onkeydown(e: KeyboardEvent) {
		const t = e.target as HTMLElement | null;
		if (e.altKey || e.ctrlKey || e.metaKey || t?.closest('input, textarea, select, [contenteditable], .cm-editor')) return;
		if (e.key === 'ArrowLeft' && prev) goto(`?p=${prev}`);
		if (e.key === 'ArrowRight' && next) goto(`?p=${next}`);
	}

	function confirmFinish(e: MouseEvent) {
		const left = a.checkpoints - a.passed;
		if (!confirm(`Finish this attempt now? ${left} checkpoint${left === 1 ? '' : 's'} not passed yet; the attempt keeps its result as it stands.`)) e.preventDefault();
	}
</script>

<svelte:window {onkeydown} />

<svelte:head>
	<title>{title} · Attempt {a.id} · {data.problem.title} · Lunabitat</title>
</svelte:head>

<header class="panel bar">
	<div class="line">
		<span>Attempt {a.id} · <AttemptVerdict attempt={a} /></span>
		<span class="muted">page {data.index + 1} of {data.pages.length}{#if a.variant !== undefined}&nbsp;· variant {a.variant + 1} of {data.problem.variants}{/if}</span>
		{#if !a.finished}
			<form method="POST" action="?/finish">
				<button class="secondary" onclick={confirmFinish} disabled={a.pending} title={a.pending ? 'Wait for the judge first' : ''}>Finish attempt</button>
			</form>
		{/if}
	</div>
	<ol class="progress" aria-label="Pages">
		{#each groups as g (g.k)}
			<li class="group">
				<span class="group-name muted">{g.k < 0 ? 'End' : `Checkpoint ${g.k + 1}`}</span>
				<span class="segments">
					{#each g.pages as p (p.i)}
						{@const state = p.i === data.index ? 'here' : !p.open ? 'locked' : p.kind === 'result' && p.checkpoint < a.passed ? 'passed' : 'open'}
						{#if p.open}
							<a class={['segment', state]} href="?p={p.i + 1}" title={p.label} aria-current={p.i === data.index ? 'page' : undefined}>{p.label}</a>
						{:else}
							<span class={['segment', state]} title="{p.label} (locked)">{p.label}</span>
						{/if}
					{/each}
				</span>
			</li>
		{/each}
	</ol>
	{#if form?.message && page.kind !== 'submit'}<p class="error">{form.message}</p>{/if}
</header>

<article class="panel page">
	<h2>{title}{#if page.kind !== 'summary'}<span class="muted kind">&nbsp;· {page.label}</span>{/if}</h2>

	{#if page.kind === 'brief' || page.kind === 'after'}
		<div class="statement">
			<!-- Statements are files in this repository, so their HTML is trusted. -->
			{@html data.html}
		</div>
		{#if data.samples && data.step}
			<SampleTests samples={data.samples} base="/problem/{data.problem.slug}/sample" query="?c={data.step.index}" entry={data.step.entry} />
		{/if}
	{:else if page.kind === 'submit' && data.step}
		{#if data.closed}
			<!-- Nothing to submit here any more: what was submitted, read-only. -->
			<p class="muted">
				{#if data.closed === 'finished'}
					This attempt is finished{data.submitted ? '; this is the last answer you submitted to this checkpoint' : ''}.
				{:else if data.closed === 'passed'}
					This checkpoint is passed; this is the answer that was accepted.
				{:else}
					Your answer is being judged: <a href="?p={data.index + 2}">see the result</a>. You can change it once the judge is done.
				{/if}
			</p>
			{#if data.submitted}
				<p>
					<a href="/submission/{data.submitted.id}">Submission #{data.submitted.id}</a> ·
					<Verdict verdict={data.submitted.verdict} failedTest={data.submitted.failed_test} score={data.submitted.score} />
				</p>
				{#if data.submitted.uploadName !== null}
					<p>Predictions file <code>{data.submitted.uploadName}</code>.</p>
				{:else if data.step.kind === 'answer'}
					<AnswerView code={data.submitted.code} fields={data.step.fields} />
				{:else}
					<pre class="code">{data.submitted.code}</pre>
				{/if}
			{:else}
				<p class="muted">Nothing was submitted to this checkpoint.</p>
			{/if}
		{:else if data.starter !== null}
			<SubmitForm
				step={data.step}
				draftKey="{data.problem.slug}@{data.step.index}{data.attempt.variant !== undefined ? `#${data.attempt.variant}` : ''}"
				starter={data.starter}
				failed={form}
				action="?/submit"
				checkpoint={data.step.index}
				rubric={data.rubric}
			/>
		{/if}
	{:else if page.kind === 'result'}
		{#if data.latest}
			<p class="muted">
				Submission <a href="/submission/{data.latest.id}">#{data.latest.id}</a>{#if data.history.length > 1}, the latest of {data.history.length}{/if}.
				{#if !a.finished && page.checkpoint === a.current && !pending && data.latest.verdict !== 'AC'}
					<a href="?p={data.index}">Change your answer and submit again</a>.
				{/if}
			</p>
			<RunResult s={data.latest} machines={data.machines} />
			{#if data.regrade !== null && data.step}
				<form method="POST" action="?/submit" class="regrade">
					<input type="hidden" name="checkpoint" value={data.step.index} />
					<input type="hidden" name="code" value={data.regrade} />
					<button>Grade again</button>
					<label class="muted">
						by
						<select name="grader" value={data.latest.grader ?? DEFAULT_GRADER}>
							{#each GRADERS as g (g.id)}<option value={g.id}>{g.label}</option>{/each}
						</select>
					</label>
					<span class="muted">The same answer, graded once more: the model's grades can vary a little.</span>
				</form>
			{/if}
			{#if data.history.length > 1}
				<h3>Earlier submissions to this checkpoint</h3>
				<ul class="history">
					{#each data.history.slice(0, -1).reverse() as r (r.id)}
						<li><a href="/submission/{r.id}">#{r.id}</a> <Verdict verdict={r.verdict} failedTest={r.failed_test} score={r.score} /></li>
					{/each}
				</ul>
			{/if}
		{:else if !a.finished && page.checkpoint === a.current}
			<p class="muted">Nothing submitted to this checkpoint yet. <a href="?p={data.index}">Submit an answer</a>.</p>
		{:else}
			<p class="muted">Nothing was submitted to this checkpoint.</p>
		{/if}
	{:else if page.kind === 'summary'}
		<p><AttemptVerdict attempt={a} /></p>
		<table class="grid">
			<thead><tr><th>Checkpoint</th><th>Last submission</th></tr></thead>
			<tbody>
				{#each data.runs as r, k (k)}
					<tr>
						<td>{k + 1}: {data.problem.checkpoints?.[k]?.title}</td>
						<td>
							{#if r}<a href="/submission/{r.id}">#{r.id}</a> <Verdict verdict={r.verdict} failedTest={r.failed_test} score={r.score} />{:else}<span class="muted">not reached</span>{/if}
						</td>
					</tr>
				{/each}
			</tbody>
		</table>
		<p><a href="/problem/{data.problem.slug}">Back to the problem</a>, where a new attempt can start.</p>
	{/if}
</article>

<nav class="turn" aria-label="Turn the page">
	{#if prev}<a class="button secondary" href="?p={prev}">← Previous</a>{:else}<span></span>{/if}
	{#if next}
		<a class="button" href="?p={next}">Next →</a>
	{:else if page.kind === 'result' && page.checkpoint === a.current && !a.finished}
		<span class="muted">Get this checkpoint accepted to go on.</span>
	{/if}
</nav>

<style>
	.regrade {
		display: flex;
		gap: 0.75rem;
		align-items: center;
		flex-wrap: wrap;
		margin: 1rem 0;
	}
	.bar {
		display: grid;
		gap: 0.6rem;
		margin-bottom: 1rem;
	}
	.line {
		display: flex;
		align-items: center;
		gap: 1rem;
		flex-wrap: wrap;
	}
	.line form {
		margin: 0 0 0 auto;
	}
	.progress {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem 1.25rem;
		list-style: none;
		margin: 0;
		padding: 0;
	}
	.group {
		display: grid;
		gap: 0.2rem;
	}
	.group-name {
		font-size: 0.75em;
	}
	.segments {
		display: flex;
		gap: 3px;
	}
	.segment {
		font-size: 0.75em;
		padding: 0.1rem 0.45rem;
		border-radius: 3px;
		border: 1px solid var(--border);
		background: #fafbfc;
		color: var(--text);
		text-decoration: none;
		white-space: nowrap;
	}
	.segment.passed {
		border-color: var(--ok);
		color: var(--ok);
	}
	.segment.here {
		background: var(--accent);
		border-color: var(--accent);
		color: #fff;
	}
	.segment.locked {
		color: var(--muted);
		opacity: 0.55;
	}
	.page {
		min-height: 16rem;
	}
	h2 {
		margin: 0 0 0.75rem;
		font-size: 1.25rem;
	}
	.kind {
		font-weight: normal;
		font-size: 0.8em;
	}
	h3 {
		font-size: 1rem;
		margin: 1.25rem 0 0.4rem;
	}
	.statement :global {
		h2 {
			font-size: 1.1rem;
			margin: 1.4rem 0 0.4rem;
		}
	}
	.history {
		margin: 0;
		padding-left: 1.2rem;
		font-size: 0.9em;
	}
	.turn {
		display: flex;
		justify-content: space-between;
		align-items: center;
		margin-top: 1rem;
	}
	.turn .button {
		font-weight: 600;
		padding: 0.5rem 1.4rem;
		text-decoration: none;
	}
	.error {
		color: var(--bad);
		margin: 0;
	}
	.code {
		max-height: 32rem;
		overflow: auto;
	}
</style>
