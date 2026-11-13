<script lang="ts">
	import '../app.css';
	import { page } from '$app/state';

	let { children } = $props();

	const links = [
		{ href: '/', label: 'Problemset' },
		{ href: '/submissions', label: 'Submissions' }
	];
</script>

<svelte:head>
	<title>Lunabitat</title>
</svelte:head>

<header>
	<div class="inner">
		<a class="brand" href="/">Lunabitat</a>
		<nav>
			{#each links as link (link.href)}
				<a href={link.href} class={{ active: page.url.pathname === link.href }}>{link.label}</a>
			{/each}
		</nav>
	</div>
</header>

<main>
	{@render children()}
</main>

<style>
	header {
		background: var(--panel);
		border-bottom: 1px solid var(--border);
	}
	.inner,
	main {
		max-width: 1200px;
		margin: 0 auto;
		padding: 0 1rem;
	}
	.inner {
		display: flex;
		align-items: center;
		gap: 2rem;
		height: 3.25rem;
	}
	.brand {
		font-weight: 700;
		font-size: 1.2rem;
		color: var(--text);
	}
	nav {
		display: flex;
		gap: 1.25rem;
	}
	nav a {
		color: var(--muted);
		font-weight: 500;
	}
	nav a.active {
		color: var(--accent);
	}
	main {
		padding-top: 1.25rem;
		padding-bottom: 3rem;
	}
</style>
