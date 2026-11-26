<script lang="ts">
	import EntryTable from '$lib/EntryTable.svelte';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
</script>

<svelte:head>
	<title>My submissions · {data.problem.title} · Lunabitat</title>
</svelte:head>

<EntryTable entries={data.entries}>
	{#snippet empty()}
		{#if data.problem.checkpoints?.length}
			No attempts yet. <a href="/problem/{data.problem.slug}">Start one from the problem page</a>.
		{:else}
			No submissions yet. <a href="/problem/{data.problem.slug}/submit">Submit a solution</a>
		{/if}
	{/snippet}
</EntryTable>
