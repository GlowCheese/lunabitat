<script lang="ts">
	import { page } from '$app/state';
	import Rating from '$lib/Rating.svelte';
	import type { LayoutProps } from './$types';

	let { data, children }: LayoutProps = $props();

	let base = $derived(`/problem/${data.problem.slug}`);
	let tabs = $derived([
		{ href: base, label: 'Problem' },
		{ href: `${base}/submit`, label: 'Submit' }
	]);
</script>

<header class="panel">
	<div class="title">
		<h1>{data.problem.title}</h1>
		<p class="muted">
			tier {data.problem.tier} · rating <Rating rating={data.problem.rating} /> · allowed libraries:
			{#each ['numpy', ...data.problem.libraries] as lib (lib)}
				<code>{lib}</code>
			{/each}
		</p>
	</div>
	<nav aria-label="Problem views">
		{#each tabs as tab (tab.href)}
			<a href={tab.href} class={{ active: page.url.pathname === tab.href }} aria-current={page.url.pathname === tab.href ? 'page' : undefined}>
				{tab.label}
			</a>
		{/each}
	</nav>
</header>

{@render children()}

<style>
	header {
		display: flex;
		align-items: flex-end;
		justify-content: space-between;
		gap: 1rem;
		flex-wrap: wrap;
		margin-bottom: 1rem;
		padding-bottom: 0;
	}
	h1 {
		margin: 0;
		font-size: 1.4rem;
	}
	.title p {
		margin: 0.25rem 0 0.75rem;
		font-size: 0.9em;
	}
	nav {
		display: flex;
		gap: 0.25rem;
	}
	nav a {
		padding: 0.5rem 1rem;
		border: 1px solid transparent;
		border-bottom: none;
		border-radius: 6px 6px 0 0;
		color: var(--muted);
		font-weight: 600;
		text-decoration: none;
	}
	nav a:hover {
		color: var(--text);
	}
	nav a.active {
		color: var(--accent);
		border-color: var(--border);
		background: var(--bg);
		margin-bottom: -1px;
	}
</style>
