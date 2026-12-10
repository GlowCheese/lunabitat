<script lang="ts">
	import { invalidateAll } from '$app/navigation';
	import AnswerView from '$lib/AnswerView.svelte';
	import RunResult from '$lib/RunResult.svelte';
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

</script>

<svelte:head>
	<title>Submission #{s.id} · Lunabitat</title>
</svelte:head>

<div class="panel summary">
	<h1>Submission #{s.id}</h1>
	<p>
		<a href="/problem/{s.slug}">{data.title}</a>{#if data.stepTitle}&nbsp;· {data.stepTitle}{/if}
		{#if s.attempt_id}
			· <a href="/problem/{s.slug}/attempt/{s.attempt_id}">attempt {s.attempt_id}</a>
		{/if}
	</p>
	<RunResult {s} machines={data.machines} />
</div>

{#if data.uploadName !== null}
	<h2>Answer</h2>
	<p>Predictions file <code>{data.uploadName}</code>.</p>
{:else if s.feedback?.fields || data.code.startsWith('{"fields"')}
	<h2>Answer</h2>
	<AnswerView code={data.code} />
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
	h2 {
		font-size: 1.1rem;
		margin: 1.5rem 0 0.5rem;
	}
</style>
