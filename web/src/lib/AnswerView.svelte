<script lang="ts">
	// What was typed into an answer form (D-018), read-only: each field's entries as rows.
	import type { AnswerField } from '$lib/types';

	let { code, fields = [] }: { code: string; fields?: AnswerField[] } = $props();

	const rows = $derived.by(() => {
		let sent: Record<string, unknown> = {};
		try {
			sent = JSON.parse(code).fields ?? {};
		} catch {
			return null;
		}
		return Object.entries(sent).map(([name, v]) => {
			const field = fields.find((f) => f.name === name);
			const lines = typeof v === 'string' ? v.split('\n') : Array.isArray(v) ? v.map((r) => (Array.isArray(r) ? r.join('   ') : String(r))) : [String(v)];
			return { name, labelHtml: field?.labelHtml, lines };
		});
	});
</script>

{#if rows}
	<dl class="answers">
		{#each rows as r (r.name)}
			<dt>
				<!-- eslint-disable-next-line svelte/no-at-html-tags -- rendered server-side from the problem's own files -->
				{#if r.labelHtml}{@html r.labelHtml}{:else}<code>{r.name}</code>{/if}
			</dt>
			<dd><pre>{r.lines.join('\n')}</pre></dd>
		{/each}
	</dl>
{:else}
	<pre class="code">{code}</pre>
{/if}

<style>
	.answers {
		display: grid;
		gap: 0.3rem;
		margin: 0;
	}
	.answers dd {
		margin: 0 0 0.5rem;
	}
	.answers pre {
		margin: 0;
	}
</style>
