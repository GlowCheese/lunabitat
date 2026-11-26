<script lang="ts">
	import CodeEditor from '$lib/CodeEditor.svelte';
	import type { PageProps } from './$types';

	let { data, form }: PageProps = $props();
</script>

<svelte:head>
	<title>Submit · {data.problem.title} · Lunabitat</title>
</svelte:head>

<form method="POST" enctype="multipart/form-data" class="panel">
	<input type="hidden" name="checkpoint" value={data.step.index} />
	<dl>
		<dt>Problem</dt>
		<dd><a href="/problem/{data.problem.slug}">{data.problem.title}</a></dd>
		{#if data.multi}
			<dt>Checkpoint</dt>
			<dd>{data.step.index + 1}: {data.step.title}</dd>
		{/if}
		{#if data.step.kind === 'predictions'}
			<dt>Answer</dt>
			<dd>an .npy file of predictions for the test inputs (<code>np.save("predictions.npy", predictions)</code>)</dd>
		{:else}
			<dt>Language</dt>
			<dd>Python, implement <code>{data.step.entry}</code></dd>
			<dt>Libraries</dt>
			<dd>
				{#each ['numpy', ...data.step.libraries] as lib (lib)}
					<code>{lib}</code>
				{/each}
			</dd>
		{/if}
		{#if data.step.time_budget}
			<dt>Time</dt>
			<dd>{data.step.time_budget} s per test</dd>
		{/if}
	</dl>
	{#if data.step.kind === 'predictions'}
		<label>
			Predictions file
			<input type="file" name="file" accept=".npy" required />
		</label>
	{:else}
		{#key `${data.problem.slug}@${data.step.index}`}
			<CodeEditor slug={data.multi ? `${data.problem.slug}@${data.step.index}` : data.problem.slug} starter={data.starter} initial={form?.code} />
		{/key}
		<label class="muted">
			or upload a .py file (replaces the code above)
			<input type="file" name="file" accept=".py,text/x-python" />
		</label>
	{/if}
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
