<script lang="ts">
	import CodeEditor from '$lib/CodeEditor.svelte';
	import type { PageProps } from './$types';

	let { data, form }: PageProps = $props();
</script>

<svelte:head>
	<title>Submit · {data.problem.title} · Lunabitat</title>
</svelte:head>

<form method="POST" enctype="multipart/form-data" class="panel">
	<dl>
		<dt>Problem</dt>
		<dd><a href="/problem/{data.problem.slug}">{data.problem.title}</a></dd>
		<dt>Language</dt>
		<dd>Python, implement <code>{data.problem.entry}</code></dd>
		<dt>Libraries</dt>
		<dd>
			{#each ['numpy', ...data.problem.libraries] as lib (lib)}
				<code>{lib}</code>
			{/each}
		</dd>
	</dl>
	{#key data.problem.slug}
		<CodeEditor slug={data.problem.slug} starter={data.starter} initial={form?.code} />
	{/key}
	<label class="muted">
		or upload a .py file (replaces the code above)
		<input type="file" name="file" accept=".py,text/x-python" />
	</label>
	{#if form?.message}<p class="error">{form.message}</p>{/if}
	<button>Submit</button>
</form>

<style>
	form {
		display: grid;
		gap: 0.75rem;
	}
	dl {
		display: grid;
		grid-template-columns: max-content 1fr;
		gap: 0.3rem 1rem;
		margin: 0;
	}
	dt {
		color: var(--muted);
	}
	dd {
		margin: 0;
	}
	label {
		display: grid;
		gap: 0.2rem;
		font-size: 0.85em;
	}
	.error {
		color: var(--bad);
		margin: 0;
	}
	button {
		justify-self: start;
		font-weight: 600;
		padding: 0.5rem 1.75rem;
	}
</style>
