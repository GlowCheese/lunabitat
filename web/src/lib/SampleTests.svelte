<script lang="ts">
	import Visuals from '$lib/Visuals.svelte';
	import type { Samples } from '$lib/types';

	let {
		samples,
		base,
		query = '',
		entry
	}: {
		/** A promise while the judge draws them; null when they could not be drawn. */
		samples: Promise<Samples | null> | Samples | null;
		/** Where the files are served: /problem/<slug>/sample. */
		base: string;
		/** `?c=N` for a checkpoint of a multi-step problem. */
		query?: string;
		entry: string;
	} = $props();

	const pct = (x: number) => `${Math.floor(x * 100)}%`;
</script>

<section class="samples">
	{#await samples}
		<h3>Samples</h3>
		<p class="muted">Drawing the sample tests…</p>
	{:then found}
		{#if found}
			{#if found.reference}
				<p class="scored">
					Scored: each test passes when at least {pct(found.reference.need)} of its items are right. The reference
					solution scores {pct(found.reference.score)} ({found.reference.correct}/{found.reference.total}) over all tests.
				</p>
			{/if}
			{#if found.inputs}
				<p>
					<a href="{base}/{found.inputs}{query}" download>Download the test inputs (.npz)</a>: compute your predictions,
					then submit them with <code>np.save("predictions.npy", predictions)</code>.
				</p>
			{/if}
			{#if found.samples.length}
				<h3>Samples</h3>
				{#each found.samples as sample (sample.test)}
					<div class="sample">
						<h4>
							Test {sample.test + 1}
							{#if sample.npz}
								<a class="download" href="{base}/{sample.npz}{query}" download>download .npz</a>
							{/if}
						</h4>
						<Visuals rows={sample.rows} {base} {query} />
					</div>
				{/each}
				<p class="muted hint">
					Each .npz holds the arguments and, for most problems, <code>expected</code> (keys starting with <code>_</code> are the
					ground truth the checker uses):
					<code>d = np.load(path); {entry}(**&#123;k: d[k][()] for k in d if k != "expected" and not k.startswith("_")&#125;)</code>
				</p>
			{/if}
		{:else}
			<p class="muted">The samples could not be drawn.</p>
		{/if}
	{/await}
</section>

<style>
	.samples {
		margin-top: 1.5rem;
		border-top: 1px solid var(--border);
		padding-top: 0.5rem;
	}
	h3 {
		font-size: 1.1rem;
		margin: 0.6rem 0;
	}
	.sample {
		margin-bottom: 1.25rem;
	}
	h4 {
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
</style>
