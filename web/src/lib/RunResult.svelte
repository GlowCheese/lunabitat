<script lang="ts">
	import Verdict from '$lib/Verdict.svelte';
	import Visuals from '$lib/Visuals.svelte';
	import { graderLabel } from '$lib/graders';
	import type { Submission } from '$lib/types';

	let { s, machines = [] }: { s: Submission; machines?: { name: string; caps: string[] }[] } = $props();

	// A queued submission that no machine online can take (e.g. it needs a GPU and the desktop is off).
	let missing = $derived(
		s.verdict === 'QUEUED' && s.needs?.length ? s.needs.filter((n) => !machines.some((m) => m.caps.includes(n))) : []
	);

	const pct = (x: number) => `${Math.floor(x * 100)}%`;
	const ms = (t: number | null) => (t === null ? '' : `${Math.round(t * 1000)} ms`);
</script>

<div class="summary">
	<p>
		<Verdict verdict={s.verdict} failedTest={s.failed_test} score={s.score} />
		{#if s.max_time !== undefined}· {ms(s.max_time)}{/if}
	</p>
	{#if missing.length}
		<p class="muted">Waiting for a machine with: {missing.join(', ')}. It is judged as soon as one is on.</p>
	{:else if s.verdict === 'QUEUED' && !machines.length}
		<p class="muted">Waiting for a judging machine.</p>
	{/if}
	{#if s.worker}
		<p class="muted">{s.verdict === 'RUNNING' ? 'Judging on' : 'Judged on'} {s.worker}.</p>
	{/if}
	{#if s.verdict === 'AC' && !s.feedback}
		<p class="muted">Passed all {s.n_tests} tests.</p>
	{/if}
	{#if s.score && s.feedback?.fields}
		<p><strong>{s.score.correct} of {s.score.total} answers right</strong>; every box must be right.</p>
	{:else if s.score && s.feedback}
		<p>
			<strong>{s.score.correct} of {s.score.total} points</strong>; {pct(s.score.need)} of the points are needed.
		</p>
	{:else if s.score}
		<p>
			Score <strong>{pct(s.score.score)}</strong> ({s.score.correct}/{s.score.total} right over all tests); each test needs
			{pct(s.score.need)}.
		</p>
	{/if}
	{#if s.detail && !s.feedback?.fields}
		<pre class="detail">{s.detail}</pre>
	{/if}
</div>

{#if s.feedback?.fields}
	<!-- An answer form (D-018): which fields are right; the values stay hidden for the next try. -->
	<ul class="fields">
		{#each s.feedback.fields as f (f.name)}
			<li>
				<code>{f.name}</code>
				<span class={f.ok ? 'ok' : 'bad'}>{f.ok ? 'right' : 'wrong'}</span>{#if f.message}<span class="muted"> · {f.message}</span>{/if}
			</li>
		{/each}
	</ul>
{:else if s.feedback?.criteria}
	<!-- A written answer (D-012): the grader's points, comment and quote for each rubric criterion. -->
	{#if graderLabel(s.grader) ?? s.feedback.model}<p class="muted">Graded by {graderLabel(s.grader) ?? s.feedback.model}.</p>{/if}
	<ol class="feedback">
		{#each s.feedback.criteria as c (c.id)}
			<li>
				<p>
					<strong>{c.title}</strong>
					<span class={c.points === c.max ? 'ok' : c.points === 0 ? 'bad' : ''}>{c.points}/{c.max}</span>
				</p>
				{#if c.comment}<p>{c.comment}</p>{/if}
				{#if c.quote}
					<blockquote>{c.quote}</blockquote>
					{#if !c.quote_found}<p class="muted">The grader quoted words that are not in your answer, so this grade is suspect: grade it again.</p>{/if}
				{/if}
			</li>
		{/each}
	</ol>
{:else if s.tests?.length}
	<table class="grid tests">
		<thead>
			<tr><th>Test</th><th>Result</th><th>Time</th><th>Memory</th>{#if s.score}<th>Right</th>{/if}</tr>
		</thead>
		<tbody>
			{#each s.tests as t (t.test)}
				<tr>
					<td>{t.test + 1}</td>
					<td class={t.verdict === 'OK' ? 'ok' : 'bad'}>{t.verdict}</td>
					<td>{ms(t.time)}</td>
					<td>{t.mem ? `${Math.round(t.mem)} MB` : ''}</td>
					{#if s.score}<td>{t.score ? `${t.score.correct}/${t.score.total}` : ''}</td>{/if}
				</tr>
			{/each}
		</tbody>
	</table>
{/if}

{#if s.visuals?.length}
	<h2>Sample tests</h2>
	<p class="muted">Only the sample tests are drawn; the other tests stay hidden.</p>
	{#each s.visuals as v (v.test)}
		<section class="sample">
			<h3>Test {v.test + 1}</h3>
			<Visuals rows={v.rows} base="/submission/{s.id}/visual" />
		</section>
	{/each}
{/if}

<style>
	.summary p {
		margin: 0.25rem 0;
	}
	.detail {
		margin-top: 0.75rem;
		white-space: pre-wrap;
	}
	.tests {
		margin-top: 1rem;
		max-width: 520px;
	}
	.ok {
		color: var(--ok);
	}
	.bad {
		color: var(--bad);
		font-weight: 600;
	}
	.sample {
		margin-top: 0.75rem;
	}
	.fields {
		list-style: none;
		padding: 0;
		display: grid;
		gap: 0.3rem;
	}
	.feedback {
		margin: 1rem 0 0;
		padding-left: 1.25rem;
		display: grid;
		gap: 0.75rem;
	}
	.feedback p {
		margin: 0.15rem 0;
	}
	.feedback blockquote {
		margin: 0.3rem 0;
		padding-left: 0.75rem;
		border-left: 3px solid var(--border);
		color: var(--muted);
	}
	h3 {
		margin: 0 0 0.5rem;
		font-size: 0.95rem;
	}
	h2 {
		font-size: 1.1rem;
		margin: 1.5rem 0 0.5rem;
	}
</style>
