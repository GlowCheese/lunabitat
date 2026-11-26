<script lang="ts">
	import type { Panel, VisualRow } from '$lib/types';

	/** Rows of pictures and numbers drawn by the judge; `base` is the URL folder of the images, `query` goes after each. */
	let { rows, base, query = '' }: { rows: VisualRow[]; base: string; query?: string } = $props();

	const SMALL = 160; // tiny images are blown up (pixelated) to at least this
	const LARGE = 384;

	function size(p: Panel): { width: number; height: number } | null {
		if (!p.width || !p.height) return null;
		const side = Math.max(p.width, p.height);
		const k = side < SMALL ? SMALL / side : Math.min(1, LARGE / side);
		return { width: Math.round(p.width * k), height: Math.round(p.height * k) };
	}
</script>

<div class="visuals">
	{#each rows as row, r (r)}
		<div class="row">
			{#if row.label}<div class="label">{row.label}</div>{/if}
			<div class="panels">
				{#each row.panels as p, i (i)}
					{@const s = size(p)}
					<figure>
						<div class="title">{p.title}</div>
						{#if p.image}
							<img src="{base}/{p.image}{query}" alt={p.title} width={s?.width} height={s?.height} loading="lazy" />
						{/if}
						{#if p.text}<pre>{p.text}</pre>{/if}
						{#if p.caption}<figcaption class="caption">{p.caption}</figcaption>{/if}
					</figure>
				{/each}
			</div>
		</div>
	{/each}
</div>

<style>
	.visuals {
		display: grid;
		gap: 0.75rem;
	}
	.label {
		font-weight: 600;
		font-size: 0.9em;
		margin-bottom: 0.25rem;
	}
	.panels {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem;
		align-items: flex-start;
	}
	figure {
		margin: 0;
		max-width: 100%;
	}
	.title {
		font-size: 0.85em;
		color: var(--muted);
		margin-bottom: 0.2rem;
	}
	.caption {
		font-size: 0.8em;
		color: var(--muted);
		margin-top: 0.2rem;
		max-width: 384px;
	}
	img {
		display: block;
		max-width: 100%;
		height: auto;
		image-rendering: pixelated;
		border: 1px solid var(--border);
		background: repeating-conic-gradient(#eee 0 25%, #fff 0 50%) 0 0 / 12px 12px;
	}
	pre {
		margin: 0.25rem 0 0;
		padding: 0.4rem 0.6rem;
		font-size: 0.8em;
		max-width: 520px;
		max-height: 260px;
		overflow: auto;
	}
</style>
