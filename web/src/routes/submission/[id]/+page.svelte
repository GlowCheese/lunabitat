<script lang="ts">
	import { invalidateAll } from '$app/navigation';
	import Verdict from '$lib/Verdict.svelte';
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

	const ms = (t: number | null) => (t === null ? '' : `${Math.round(t * 1000)} ms`);
</script>

<svelte:head>
	<title>Submission #{s.id} · Lunabitat</title>
</svelte:head>

<div class="panel summary">
	<h1>Submission #{s.id}</h1>
	<p>
		<a href="/problem/{s.slug}">{data.title}</a> ·
		<Verdict verdict={s.verdict} failedTest={s.failed_test} />
		{#if s.max_time !== undefined}· {ms(s.max_time)}{/if}
	</p>
	{#if s.verdict === 'AC'}
		<p class="muted">Passed all {s.n_tests} tests.</p>
	{/if}
	{#if s.detail}
		<pre class="detail">{s.detail}</pre>
	{/if}
</div>

{#if s.tests?.length}
	<table class="grid tests">
		<thead>
			<tr><th>Test</th><th>Result</th><th>Time</th><th>Memory</th></tr>
		</thead>
		<tbody>
			{#each s.tests as t (t.test)}
				<tr>
					<td>{t.test + 1}</td>
					<td class={t.verdict === 'OK' ? 'ok' : 'bad'}>{t.verdict}</td>
					<td>{ms(t.time)}</td>
					<td>{t.mem ? `${Math.round(t.mem)} MB` : ''}</td>
				</tr>
			{/each}
		</tbody>
	</table>
{/if}

<h2>Source</h2>
<pre>{data.code}</pre>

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
	h2 {
		font-size: 1.1rem;
		margin: 1.5rem 0 0.5rem;
	}
</style>
