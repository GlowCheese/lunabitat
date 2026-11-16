<script lang="ts">
	import Rating from '$lib/Rating.svelte';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();
</script>

<svelte:head>
	<title>{data.problem.title} · Lunabitat</title>
</svelte:head>

<div class="layout">
	<article class="panel">
		<header>
			<h1>{data.problem.title}</h1>
			<p class="muted">
				tier {data.problem.tier} · rating <Rating rating={data.problem.rating} /> · allowed libraries:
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

	{#if data.similar.length}
		<aside class="panel">
			<h3>Similar problems</h3>
			<ul>
				{#each data.similar as p (p.slug)}
					<li><a href="/problem/{p.slug}">{p.title}</a> <Rating rating={p.rating} /></li>
				{/each}
			</ul>
		</aside>
	{/if}
</div>

<style>
	.layout {
		display: grid;
		grid-template-columns: minmax(0, 1fr) 260px;
		gap: 1.25rem;
		align-items: start;
	}
	@media (max-width: 900px) {
		.layout {
			grid-template-columns: minmax(0, 1fr);
		}
	}
	header {
		text-align: center;
		margin-bottom: 1rem;
	}
	h1 {
		margin: 0;
		font-size: 1.5rem;
	}
	header p {
		margin: 0.3rem 0 0;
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
