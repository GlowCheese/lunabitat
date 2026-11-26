<script lang="ts">
	import { page } from '$app/state';
	import type { LayoutProps } from './$types';

	let { data, children }: LayoutProps = $props();

	let base = $derived(`/problem/${data.problem.slug}`);
	// A multi-step problem is answered inside an attempt (D-014), not on a submit page.
	let tabs = $derived([
		{ href: base, label: 'Problem' },
		data.problem.checkpoints?.length ? { href: `${base}/attempt`, label: 'Attempt' } : { href: `${base}/submit`, label: 'Submit' },
		{ href: `${base}/submissions`, label: 'My submissions' }
	]);
	let here = $derived((href: string) =>
		href.endsWith('/attempt') ? page.url.pathname.startsWith(href) : page.url.pathname === href
	);
</script>

<nav aria-label="Problem">
	{#each tabs as tab (tab.href)}
		<a href={tab.href} aria-current={here(tab.href) ? 'page' : undefined}>{tab.label}</a>
	{/each}
</nav>

{@render children()}

<style>
	nav {
		display: flex;
		gap: 1.75rem;
		border-bottom: 1px solid var(--border);
		margin: -0.25rem 0 1.25rem;
	}
	a {
		padding: 0.5rem 0;
		color: var(--muted);
		font-weight: 500;
		border-bottom: 2px solid transparent;
		margin-bottom: -1px;
		text-decoration: none;
	}
	a:hover {
		color: var(--text);
	}
	a[aria-current='page'] {
		color: var(--accent);
		border-bottom-color: var(--accent);
	}
</style>
