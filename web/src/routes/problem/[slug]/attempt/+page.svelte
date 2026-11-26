<script lang="ts">
	import AttemptVerdict from '$lib/AttemptVerdict.svelte';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();

	const when = (iso: string) => new Date(iso).toLocaleString('en-GB', { dateStyle: 'medium', timeStyle: 'short' });
</script>

<svelte:head>
	<title>Attempt · {data.problem.title} · Lunabitat</title>
</svelte:head>

<div class="panel">
	<p>No attempt in progress. The checkpoints open one by one, each once the one before is accepted.</p>
	<form method="POST" action="?/start">
		<button>Start an attempt</button>
	</form>
</div>

{#if data.attempts.length}
	<h2>Past attempts</h2>
	<table class="grid">
		<thead><tr><th>Attempt</th><th>Started</th><th>Result</th></tr></thead>
		<tbody>
			{#each data.attempts as a (a.id)}
				<tr>
					<td><a href="/problem/{data.problem.slug}/attempt/{a.id}">{a.id}</a></td>
					<td>{when(a.started)}</td>
					<td><AttemptVerdict attempt={a} /></td>
				</tr>
			{/each}
		</tbody>
	</table>
{/if}

<style>
	p {
		margin: 0 0 0.75rem;
	}
	form {
		margin: 0;
	}
	button {
		font-weight: 600;
		padding: 0.5rem 1.5rem;
	}
	h2 {
		font-size: 1.1rem;
		margin: 1.5rem 0 0.5rem;
	}
</style>
