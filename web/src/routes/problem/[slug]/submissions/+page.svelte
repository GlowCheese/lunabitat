<script lang="ts">
	import Verdict from '$lib/Verdict.svelte';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();

	const when = (iso: string) => new Date(iso).toLocaleString('en-GB', { dateStyle: 'medium', timeStyle: 'short' });
</script>

<svelte:head>
	<title>My submissions · {data.problem.title} · Lunabitat</title>
</svelte:head>

<table class="grid">
	<thead>
		<tr>
			<th>#</th>
			<th>When</th>
			<th>Verdict</th>
			<th>Time</th>
		</tr>
	</thead>
	<tbody>
		{#each data.submissions as s (s.id)}
			<tr>
				<td><a href="/submission/{s.id}">{s.id}</a></td>
				<td>{when(s.created)}</td>
				<td><Verdict verdict={s.verdict} failedTest={s.failed_test} score={s.score} /></td>
				<td>{s.max_time !== undefined ? `${Math.round(s.max_time * 1000)} ms` : ''}</td>
			</tr>
		{:else}
			<tr><td colspan="4" class="muted">No submissions yet. <a href="/problem/{data.problem.slug}/submit">Submit a solution</a></td></tr>
		{/each}
	</tbody>
</table>
