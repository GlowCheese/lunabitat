<script lang="ts">
	import type { Snippet } from 'svelte';
	import AttemptVerdict from '$lib/AttemptVerdict.svelte';
	import Verdict from '$lib/Verdict.svelte';
	import type { Entry } from '$lib/types';

	let {
		entries,
		titles,
		empty
	}: {
		entries: Entry[];
		/** Problem titles by slug: shows a Problem column. */
		titles?: Record<string, string>;
		empty: Snippet;
	} = $props();

	const when = (iso: string) => new Date(iso).toLocaleString('en-GB', { dateStyle: 'medium', timeStyle: 'short' });
	const ms = (t?: number) => (t !== undefined ? `${Math.round(t * 1000)} ms` : '');
</script>

<table class="grid">
	<thead>
		<tr>
			<th>#</th>
			<th>When</th>
			{#if titles}<th>Problem</th>{/if}
			<th>Verdict</th>
			<th>Time</th>
		</tr>
	</thead>
	<tbody>
		{#each entries as e (e.kind + (e.kind === 'attempt' ? e.attempt.id : e.submission.id))}
			{@const slug = e.kind === 'attempt' ? e.attempt.slug : e.submission.slug}
			<tr>
				{#if e.kind === 'attempt'}
					<td><a href="/problem/{slug}/attempt/{e.attempt.id}">attempt {e.attempt.id}</a></td>
				{:else}
					<td><a href="/submission/{e.submission.id}">{e.submission.id}</a></td>
				{/if}
				<td>{when(e.at)}</td>
				{#if titles}<td><a href="/problem/{slug}">{titles[slug] ?? slug}</a></td>{/if}
				{#if e.kind === 'attempt'}
					<td><AttemptVerdict attempt={e.attempt} /></td>
					<td></td>
				{:else}
					<td><Verdict verdict={e.submission.verdict} failedTest={e.submission.failed_test} score={e.submission.score} /></td>
					<td>{ms(e.submission.max_time)}</td>
				{/if}
			</tr>
		{:else}
			<tr><td colspan={titles ? 5 : 4} class="muted">{@render empty()}</td></tr>
		{/each}
	</tbody>
</table>
