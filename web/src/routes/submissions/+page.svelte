<script lang="ts">
	import EntryTable from '$lib/EntryTable.svelte';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
</script>

<svelte:head>
	<title>Submissions · Lunabitat</title>
</svelte:head>

<EntryTable entries={data.entries} titles={data.titles}>
	{#snippet empty()}No submissions yet. Pick a problem and submit.{/snippet}
</EntryTable>
