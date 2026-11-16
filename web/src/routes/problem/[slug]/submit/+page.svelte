<script lang="ts">
	import CodeEditor from '$lib/CodeEditor.svelte';
	import Verdict from '$lib/Verdict.svelte';
	import type { PageProps } from './$types';

	let { data, form }: PageProps = $props();
</script>

<svelte:head>
	<title>Submit · {data.problem.title} · Lunabitat</title>
</svelte:head>

<div class="layout">
	<form method="POST" enctype="multipart/form-data" class="panel">
		<p class="muted">
			Implement <code>{data.problem.entry}</code> in Python. Paste or write it below, or upload a file.
		</p>
		{#key data.problem.slug}
			<CodeEditor slug={data.problem.slug} starter={data.starter} initial={form?.code} />
		{/key}
		<label class="muted">
			or upload a .py file (replaces the code above)
			<input type="file" name="file" accept=".py,text/x-python" />
		</label>
		{#if form?.message}<p class="error">{form.message}</p>{/if}
		<button class="primary">Submit</button>
	</form>

	<aside>
		<div class="panel">
			<h3>Your submissions</h3>
			{#if data.submissions.length}
				<ul>
					{#each data.submissions as s (s.id)}
						<li>
							<a href="/submission/{s.id}">#{s.id}</a>
							<Verdict verdict={s.verdict} failedTest={s.failed_test} />
						</li>
					{/each}
				</ul>
			{:else}
				<p class="muted">None yet.</p>
			{/if}
		</div>
	</aside>
</div>

<style>
	.layout {
		display: grid;
		grid-template-columns: 1fr 260px;
		gap: 1.25rem;
		align-items: start;
	}
	@media (max-width: 900px) {
		.layout {
			grid-template-columns: 1fr;
		}
	}
	form {
		display: grid;
		gap: 0.75rem;
	}
	form > p {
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
	.primary {
		justify-self: start;
		font-weight: 600;
		padding: 0.5rem 1.5rem;
	}
	h3 {
		margin: 0 0 0.5rem;
		font-size: 1rem;
	}
	ul {
		list-style: none;
		padding: 0;
		margin: 0;
		display: grid;
		gap: 0.3rem;
	}
	aside p {
		margin: 0;
	}
</style>
