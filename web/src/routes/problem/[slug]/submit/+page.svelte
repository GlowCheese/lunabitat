<script lang="ts">
	import SubmitForm from '$lib/SubmitForm.svelte';
	import type { PageProps } from './$types';

	let { data, form }: PageProps = $props();
</script>

<svelte:head>
	<title>Submit · {data.problem.title} · Lunabitat</title>
</svelte:head>

<div class="panel">
	<SubmitForm step={data.step} draftKey={data.problem.slug} starter={data.starter} failed={form}>
		{#snippet facts()}
			<dt>Problem</dt>
			<dd><a href="/problem/{data.problem.slug}">{data.problem.title}</a></dd>
		{/snippet}
	</SubmitForm>
</div>
