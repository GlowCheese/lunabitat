<script lang="ts">
	import { invalidateAll } from '$app/navigation';
	import Verdict from '$lib/Verdict.svelte';
	import Visuals from '$lib/Visuals.svelte';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();

	let s = $derived(data.submission);
	let pending = $derived(s.verdict === 'QUEUED' || s.verdict === 'RUNNING');

	// Poll the server until the judge has finished.
	$effect(() => {
		if (!pending) return;
		const timer = setInterval(() => invalidateAll(), 1000);
		return () => clearInterval(timer);
	});

	// A queued submission that no machine online can take (e.g. it needs a GPU and the desktop is off).
	let missing = $derived(
		s.verdict === 'QUEUED' && s.needs?.length
			? s.needs.filter((n) => !data.machines.some((m) => m.caps.includes(n)))
			: []
	);

	const pct = (x: number) => `${Math.floor(x * 100)}%`;
	const ms = (t: number | null) => (t === null ? '' : `${Math.round(t * 1000)} ms`);
</script>

<svelte:head>
	<title>Submission #{s.id} · Lunabitat</title>
</svelte:head>

<div class="panel summary">
	<h1>Submission #{s.id}</h1>
	<p>
		<a href="/problem/{s.slug}">{data.title}</a>{#if data.stepTitle}&nbsp;· {data.stepTitle}{/if} ·
		<Verdict verdict={s.verdict} failedTest={s.failed_test} score={s.score} />
		{#if s.max_time !== undefined}· {ms(s.max_time)}{/if}
	</p>
	{#if missing.length}
		<p class="muted">Waiting for a machine with: {missing.join(', ')}. It is judged as soon as one is on.</p>
	{:else if s.verdict === 'QUEUED' && !data.machines.length}
		<p class="muted">Waiting for a judging machine.</p>
	{/if}
	{#if s.worker}
		<p class="muted">{s.verdict === 'RUNNING' ? 'Judging on' : 'Judged on'} {s.worker}.</p>
	{/if}
	{#if s.verdict === 'AC'}
		<p class="muted">Passed all {s.n_tests} tests.</p>
	{/if}
	{#if s.score}
		<p>
			Score <strong>{pct(s.score.score)}</strong> ({s.score.correct}/{s.score.total} right over all tests);
			each test needs {pct(s.score.need)}.
		</p>
	{/if}
	{#if s.detail}
		<pre class="detail">{s.detail}</pre>
	{/if}
</div>

{#if s.tests?.length}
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
		<section class="panel sample">
			<h3>Test {v.test + 1}</h3>
			<Visuals rows={v.rows} base="/submission/{s.id}/visual" />
		</section>
	{/each}
{/if}

{#if data.uploadName !== null}
	<h2>Answer</h2>
	<p>Predictions file <code>{data.uploadName}</code>.</p>
{:else}
	<h2>Source</h2>
	<pre>{data.code}</pre>
{/if}

<style>
	h1 {
		margin: 0 0 0.25rem;
		font-size: 1.3rem;
	}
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
	h3 {
		margin: 0 0 0.5rem;
		font-size: 0.95rem;
	}
	h2 {
		font-size: 1.1rem;
		margin: 1.5rem 0 0.5rem;
	}
</style>
