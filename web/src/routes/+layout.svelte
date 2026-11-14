<script lang="ts">
	import '../app.css';
	import { page } from '$app/state';
	import type { LayoutProps } from './$types';

	let { data, children }: LayoutProps = $props();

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
			{#each data.user ? links : [] as link (link.href)}
				<a href={link.href} class={{ active: page.url.pathname === link.href }}>{link.label}</a>
			{/each}
		</nav>
		{#if data.user}
			<form method="POST" action="/logout" class="account">
				<span>{data.user.username}</span>
				<button class="secondary">Log out</button>
			</form>
		{/if}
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
	.account {
		margin-left: auto;
		display: flex;
		align-items: center;
		gap: 0.75rem;
		font-weight: 500;
	}
	main {
		padding-top: 1.25rem;
		padding-bottom: 3rem;
	}
</style>
