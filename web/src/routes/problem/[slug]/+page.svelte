<script lang="ts">
	import AttemptVerdict from '$lib/AttemptVerdict.svelte';
	import Rating from '$lib/Rating.svelte';
	import SampleTests from '$lib/SampleTests.svelte';
	import { placeOf } from '$lib/subjects';
	import Verdict from '$lib/Verdict.svelte';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();

	const when = (iso: string) => new Date(iso).toLocaleString('en-GB', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
	let one = $derived(data.steps[0]);
</script>

<svelte:head>
	<title>{data.problem.title} · Lunabitat</title>
</svelte:head>

<div class="layout">
	<article class="panel">
		<header>
			<h1>{data.problem.title}</h1>
			<p class="muted">
				{placeOf(data.problem)} · rating <Rating rating={data.problem.rating} /> · allowed libraries:
				{#each ['numpy', ...data.problem.libraries] as lib (lib)}
					<code>{lib}</code>
				{/each}
			</p>
			{#if data.problem.composer}
				<p class="muted credits">
					composed by {data.problem.composer}{#if data.problem.reviewer}, reviewed by {data.problem.reviewer}{/if}
				</p>
			{/if}
		</header>

		{#if data.multi}
			<ol class="steps">
				{#each data.steps as st (st.index)}
					<li>
						<strong>Checkpoint {st.index + 1}: {st.title}</strong>
						<span class="muted">
							{#if st.kind === 'predictions'}an .npy file of predictions{:else if st.kind === 'text'}a written answer{:else if st.kind === 'answer'}numbers, vectors or matrices typed in{:else if st.signature}<code>{st.signature}</code>{:else}Python, implement <code>{st.entry}</code>{/if}
							{#if st.time_budget}· {st.time_budget} s per test{/if}
							{#if st.needs.length}· judged on a machine with {st.needs.join(', ')}{/if}
						</span>
					</li>
				{/each}
			</ol>
		{:else if one.time_budget || one.needs.length}
			<p class="muted facts">
				Python, implement {one.entry}
				{#if one.time_budget}· {one.time_budget} s per test{/if}
				{#if one.needs.length}· judged on a machine with {one.needs.join(', ')}{/if}
			</p>
		{/if}

		<div class="statement">
			<!-- Statements are files in this repository, so their HTML is trusted. -->
			{@html data.html}
		</div>

		{#if data.multi}
			<div class="start">
				{#if data.open}
					<a class="button" href="/problem/{data.problem.slug}/attempt/{data.open.id}">Continue your attempt</a>
					<span class="muted">checkpoint {data.open.current + 1} of {data.open.checkpoints}</span>
				{:else}
					<form method="POST" action="/problem/{data.problem.slug}/attempt?/start">
						<button>Start an attempt</button>
					</form>
					<span class="muted">The checkpoints open one by one, each once the one before is accepted.</span>
				{/if}
			</div>
		{:else}
			<SampleTests samples={data.samples} base="/problem/{data.problem.slug}/sample" entry={one.entry} />
		{/if}
	</article>

	<aside>
		<section class="panel">
			<h3>Tags</h3>
			<div class="tags">
				{#each data.problem.tags as t (t)}<a class="tag" href="/?tag={t}">{t}</a>{/each}
			</div>
		</section>

		<section class="panel">
			<h3>{data.multi ? 'Recent attempts' : 'Recent submissions'}</h3>
			{#if data.recent.length}
				<table>
					<tbody>
						{#each data.recent as e (e.kind + (e.kind === 'attempt' ? e.attempt.id : e.submission.id))}
							<tr>
								{#if e.kind === 'attempt'}
									<td><a href="/problem/{data.problem.slug}/attempt/{e.attempt.id}">attempt {e.attempt.id}</a></td>
									<td class="muted">{when(e.at)}</td>
									<td><AttemptVerdict attempt={e.attempt} /></td>
								{:else}
									<td><a href="/submission/{e.submission.id}">#{e.submission.id}</a></td>
									<td class="muted">{when(e.at)}</td>
									<td><Verdict verdict={e.submission.verdict} failedTest={e.submission.failed_test} score={e.submission.score} /></td>
								{/if}
							</tr>
						{/each}
					</tbody>
				</table>
				<a class="more" href="/problem/{data.problem.slug}/submissions">All my submissions →</a>
			{:else if !data.multi}
				<p class="muted">None yet. <a href="/problem/{data.problem.slug}/submit">Submit a solution</a></p>
			{:else}
				<p class="muted">None yet.</p>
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
	.credits {
		font-size: 0.8em;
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
	.facts {
		font-size: 0.9em;
		margin-top: 0;
	}
	.steps {
		margin: 0 0 1rem;
		padding-left: 0;
		list-style: none;
		display: grid;
		gap: 0.35rem;
		font-size: 0.92em;
	}
	.steps li {
		display: grid;
		gap: 0.1rem;
	}
	.start {
		display: flex;
		align-items: center;
		gap: 1rem;
		flex-wrap: wrap;
		margin-top: 1.5rem;
		border-top: 1px solid var(--border);
		padding-top: 1rem;
	}
	.start form {
		margin: 0;
	}
	.start button,
	.button {
		font-weight: 600;
		padding: 0.5rem 1.5rem;
	}
	.start .muted {
		font-size: 0.9em;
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
