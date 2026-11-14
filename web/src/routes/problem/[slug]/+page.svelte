<script lang="ts">
	import Rating from '$lib/Rating.svelte';
	import Verdict from '$lib/Verdict.svelte';
	import type { PageProps } from './$types';

	let { data, form }: PageProps = $props();
</script>

<svelte:head>
	<title>{data.problem.title} · Lunabitat</title>
</svelte:head>

<div class="layout">
	<article class="panel">
		<header>
			<h1>{data.problem.title}</h1>
			<p class="muted">
				tier {data.problem.tier} · rating <Rating rating={data.problem.rating} /> · implement
				<code>{data.problem.entry}</code> in Python
			</p>
			<p class="muted libraries">
				allowed libraries:
				{#each ['numpy', ...data.problem.libraries] as lib (lib)}
					<code>{lib}</code>
				{/each}
			</p>
		</header>
		<div class="statement">
			<!-- Statements are files in this repository, so their HTML is trusted. -->
			{@html data.html}
		</div>
		<footer>
			{#each data.problem.topics as t (t)}<a class="tag" href="/?topic={t}">{t}</a>{/each}
		</footer>
	</article>

	<aside>
		<form method="POST" enctype="multipart/form-data" class="panel submit">
			<h3>Submit</h3>
			<textarea name="code" rows="14" spellcheck="false" wrap="off" value={form?.code ?? data.starter}></textarea>
			<label class="muted">
				or upload a .py file
				<input type="file" name="file" accept=".py,text/x-python" />
			</label>
			{#if form?.message}<p class="error">{form.message}</p>{/if}
			<button>Submit</button>
		</form>

		{#if data.submissions.length}
			<div class="panel">
				<h3>Your submissions</h3>
				<ul>
					{#each data.submissions as s (s.id)}
						<li>
							<a href="/submission/{s.id}">#{s.id}</a>
							<Verdict verdict={s.verdict} failedTest={s.failed_test} />
						</li>
					{/each}
				</ul>
			</div>
		{/if}

		{#if data.similar.length}
			<div class="panel">
				<h3>Similar problems</h3>
				<ul>
					{#each data.similar as p (p.slug)}
						<li><a href="/problem/{p.slug}">{p.title}</a> <Rating rating={p.rating} /></li>
					{/each}
				</ul>
			</div>
		{/if}
	</aside>
</div>

<style>
	.layout {
		display: grid;
		grid-template-columns: 1fr 360px;
		gap: 1.25rem;
		align-items: start;
	}
	@media (max-width: 900px) {
		.layout {
			grid-template-columns: 1fr;
		}
	}
	h1 {
		margin: 0;
		font-size: 1.5rem;
		text-align: center;
	}
	header p {
		text-align: center;
		margin: 0.25rem 0 0;
	}
	header p.libraries {
		margin-bottom: 1rem;
		font-size: 0.9em;
	}
	.statement :global {
		h2 {
			font-size: 1.1rem;
			margin: 1.4rem 0 0.4rem;
		}
	}
	footer {
		margin-top: 1.5rem;
		padding-top: 0.75rem;
		border-top: 1px solid var(--border);
	}
	aside {
		display: grid;
		gap: 1rem;
	}
	h3 {
		margin: 0 0 0.5rem;
		font-size: 1rem;
	}
	.submit {
		display: grid;
		gap: 0.6rem;
	}
	textarea {
		width: 100%;
		font-family: var(--mono);
		font-size: 0.85em;
		tab-size: 4;
		white-space: pre;
		overflow-x: auto;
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
	ul {
		list-style: none;
		padding: 0;
		margin: 0;
		display: grid;
		gap: 0.3rem;
	}
</style>
