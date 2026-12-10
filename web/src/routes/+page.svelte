<script lang="ts">
	import Rating from '$lib/Rating.svelte';
	import { placeOf } from '$lib/subjects';
	import type { PageProps } from './$types';

	let { data }: PageProps = $props();

	let solved = $derived(new Set(data.solved));
	let attempted = $derived(new Set(data.attempted));
	let randomHref = $derived(`/random?${new URLSearchParams(
		Object.entries({ ...data.filters, status: 'unsolved' })
			.filter(([, v]) => v !== null && v !== '' && v !== 'all')
			.map(([k, v]) => [k, String(v)])
	)}`);
</script>

<svelte:head>
	<title>Problemset · Lunabitat</title>
</svelte:head>

<div class="layout">
	<section>
		<table class="grid">
			<thead>
				<tr>
					<th class="status"></th>
					<th>Name</th>
					<th class="num">Tier</th>
					<th class="num">Rating</th>
				</tr>
			</thead>
			<tbody>
				{#each data.problems as p (p.slug)}
					<tr class={{ solved: solved.has(p.slug) }}>
						<td class="status">
							{#if solved.has(p.slug)}<span class="ok" title="Solved">✓</span>{:else if attempted.has(p.slug)}<span class="tried" title="Attempted">✗</span>{/if}
						</td>
						<td>
							<a href="/problem/{p.slug}">{p.title}</a>
							<div class="tags">
								{#each p.tags as t (t)}<a class="tag" href="/?tag={t}">{t}</a>{/each}
							</div>
						</td>
						<td class="num">{placeOf(p, true)}</td>
						<td class="num"><Rating rating={p.rating} /></td>
					</tr>
				{:else}
					<tr><td colspan="4" class="muted">No problems match these filters.</td></tr>
				{/each}
			</tbody>
		</table>
		<p class="muted">{data.problems.length} of {data.total} problems</p>
	</section>

	<aside>
		<form method="GET" class="panel">
			<h3>Filter</h3>
			<label>
				Search
				<input name="q" value={data.filters.q} placeholder="name" />
			</label>
			<label>
				Tag
				<select name="tag" value={data.filters.tag}>
					<option value="">any</option>
					{#each data.tags as t (t)}<option value={t}>{t}</option>{/each}
				</select>
			</label>
			<div class="row">
				<label>
					Rating from
					<input name="min" type="number" step="100" value={data.filters.min ?? ''} />
				</label>
				<label>
					to
					<input name="max" type="number" step="100" value={data.filters.max ?? ''} />
				</label>
			</div>
			<label>
				Status
				<select name="status" value={data.filters.status}>
					<option value="all">all</option>
					<option value="unsolved">unsolved</option>
					<option value="solved">solved</option>
				</select>
			</label>
			<div class="actions">
				<button>Apply</button>
				<a class="button secondary" href="/">Reset</a>
			</div>
		</form>

		<div class="panel random">
			<a class="button" href={randomHref}>Pick a random unsolved problem</a>
			<p class="muted">Uses the filters above.</p>
		</div>
	</aside>
</div>

<style>
	.layout {
		display: grid;
		grid-template-columns: 1fr 280px;
		gap: 1.25rem;
		align-items: start;
	}
	@media (max-width: 800px) {
		.layout {
			grid-template-columns: 1fr;
		}
	}
	.status {
		width: 2rem;
		text-align: center;
	}
	.num {
		width: 5rem;
		text-align: center;
	}
	.ok {
		color: var(--ok);
		font-weight: 700;
	}
	.tried {
		color: var(--bad);
		font-weight: 700;
	}
	.tags {
		margin-top: 0.15rem;
	}
	aside {
		display: grid;
		gap: 1rem;
	}
	h3 {
		margin: 0 0 0.5rem;
		font-size: 1rem;
	}
	label {
		display: grid;
		gap: 0.15rem;
		margin-bottom: 0.6rem;
		font-size: 0.9em;
	}
	.row {
		display: grid;
		grid-template-columns: 1fr 1fr;
		gap: 0.5rem;
	}
	.row input {
		width: 100%;
	}
	.actions {
		display: flex;
		gap: 0.5rem;
	}
	.random .button {
		display: block;
		text-align: center;
	}
	.random p {
		margin: 0.4rem 0 0;
		font-size: 0.85em;
	}
</style>
