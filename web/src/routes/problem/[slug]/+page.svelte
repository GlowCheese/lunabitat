<script lang="ts">
	import Rating from '$lib/Rating.svelte';
	import Verdict from '$lib/Verdict.svelte';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
</script>

<svelte:head>
	<title>{data.problem.title} · Lunabitat</title>
</svelte:head>

<div class="layout">
	<article class="panel">
		<div class="statement">
			<!-- Statements are files in this repository, so their HTML is trusted. -->
			{@html data.html}
		</div>
		<footer>
			{#each data.problem.topics as t (t)}<a class="tag" href="/?topic={t}">{t}</a>{/each}
		</footer>
	</article>

	<aside>
		<a class="button submit" href="/problem/{data.problem.slug}/submit">Submit a solution →</a>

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
		grid-template-columns: 1fr 280px;
		gap: 1.25rem;
		align-items: start;
	}
	@media (max-width: 900px) {
		.layout {
			grid-template-columns: 1fr;
		}
	}
	.statement :global {
		h2 {
			font-size: 1.1rem;
			margin: 1.4rem 0 0.4rem;
		}
		> :first-child {
			margin-top: 0;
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
	.submit {
		text-align: center;
		font-weight: 600;
		padding: 0.6rem 1rem;
		text-decoration: none;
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
</style>
