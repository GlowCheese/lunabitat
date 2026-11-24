<script lang="ts">
	import Rating from '$lib/Rating.svelte';
	import Verdict from '$lib/Verdict.svelte';
	import Visuals from '$lib/Visuals.svelte';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();

	const pct = (x: number) => `${Math.floor(x * 100)}%`;
	const when = (iso: string) => new Date(iso).toLocaleString('en-GB', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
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

		<section class="samples">
			<h2>Samples</h2>
			{#await data.samples}
				<p class="muted">Drawing the sample tests…</p>
			{:then found}
				{#if found}
					{#if found.reference}
						<p class="scored">
							Scored problem: each test passes when at least {pct(found.reference.need)} of its items are right.
							The reference solution scores {pct(found.reference.score)}
							({found.reference.correct}/{found.reference.total}) over all tests.
						</p>
					{/if}
					{#each found.samples as sample (sample.test)}
						<div class="sample">
							<h3>
								Test {sample.test + 1}
								{#if sample.npz}
									<a class="download" href="/problem/{data.problem.slug}/sample/{sample.npz}" download>download .npz</a>
								{/if}
							</h3>
							<Visuals rows={sample.rows} base="/problem/{data.problem.slug}/sample" />
						</div>
					{/each}
					<p class="muted hint">
						Each .npz holds the arguments and <code>expected</code> (keys starting with <code>_</code> are the ground
						truth the checker uses):
						<code>d = np.load(path); {data.problem.entry}(**&#123;k: d[k][()] for k in d if k != "expected" and not k.startswith("_")&#125;)</code>
					</p>
				{:else}
					<p class="muted">The samples could not be drawn.</p>
				{/if}
			{/await}
		</section>
	</article>

	<aside>
		<section class="panel">
			<h3>Tags</h3>
			<div class="tags">
				{#each data.problem.tags as t (t)}<a class="tag" href="/?tag={t}">{t}</a>{/each}
			</div>
		</section>

		<section class="panel">
			<h3>Recent submissions</h3>
			{#if data.recent.length}
				<table>
					<tbody>
						{#each data.recent as s (s.id)}
							<tr>
								<td><a href="/submission/{s.id}">#{s.id}</a></td>
								<td class="muted">{when(s.created)}</td>
								<td><Verdict verdict={s.verdict} failedTest={s.failed_test} score={s.score} /></td>
							</tr>
						{/each}
					</tbody>
				</table>
				<a class="more" href="/problem/{data.problem.slug}/submissions">All my submissions →</a>
			{:else}
				<p class="muted">None yet. <a href="/problem/{data.problem.slug}/submit">Submit a solution</a></p>
			{/if}
		</section>

		{#if data.similar.length}
			<section class="panel">
				<h3>Similar problems</h3>
				<ul>
					{#each data.similar as p (p.slug)}
						<li><a href="/problem/{p.slug}">{p.title}</a> <Rating rating={p.rating} /></li>
					{/each}
				</ul>
			</section>
		{/if}
	</aside>
</div>

<style>
	.layout {
		display: grid;
		grid-template-columns: minmax(0, 1fr) 300px;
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
	.samples {
		margin-top: 1.5rem;
		border-top: 1px solid var(--border);
		padding-top: 0.5rem;
	}
	.samples h2 {
		font-size: 1.1rem;
		margin: 0.6rem 0;
	}
	.sample {
		margin-bottom: 1.25rem;
	}
	.sample h3 {
		font-size: 0.95rem;
	}
	.download {
		font-weight: normal;
		font-size: 0.85em;
		margin-left: 0.5rem;
	}
	.scored {
		background: #f6f8fa;
		border: 1px solid var(--border);
		border-radius: 4px;
		padding: 0.5rem 0.75rem;
		font-size: 0.9em;
	}
	.hint {
		font-size: 0.85em;
	}
	aside {
		display: grid;
		gap: 1rem;
	}
	aside p {
		margin: 0;
		font-size: 0.9em;
	}
	table {
		width: 100%;
		border-collapse: collapse;
		font-size: 0.85em;
	}
	td {
		padding: 0.2rem 0.4rem 0.2rem 0;
		white-space: nowrap;
	}
	.more {
		display: inline-block;
		margin-top: 0.5rem;
		font-size: 0.85em;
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
