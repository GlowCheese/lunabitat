<script lang="ts">
	import type { Snippet } from 'svelte';
	import CodeEditor from '$lib/CodeEditor.svelte';

	type Step = { kind: 'code' | 'predictions'; entry: string; libraries: string[]; time_budget: number | null; needs: string[] };

	let {
		step,
		draftKey,
		starter,
		failed,
		action,
		refused,
		checkpoint,
		facts
	}: {
		step: Step;
		/** Where the editor keeps its draft (per problem, or per checkpoint). */
		draftKey: string;
		starter: string;
		/** What a refused submit sent back. */
		failed?: { message?: string; code?: string } | null;
		action?: string;
		/** Why nothing can be submitted right now, if so. */
		refused?: string | null;
		/** The checkpoint this form answers, inside an attempt (D-014). */
		checkpoint?: number;
		facts?: Snippet;
	} = $props();
</script>

<form method="POST" enctype="multipart/form-data" {action}>
	{#if checkpoint !== undefined}<input type="hidden" name="checkpoint" value={checkpoint} />{/if}
	<dl>
		{@render facts?.()}
		{#if step.kind === 'predictions'}
			<dt>Answer</dt>
			<dd>an .npy file of predictions for the test inputs (<code>np.save("predictions.npy", predictions)</code>)</dd>
		{:else}
			<dt>Language</dt>
			<dd>Python, implement <code>{step.entry}</code></dd>
			<dt>Libraries</dt>
			<dd>
				{#each ['numpy', ...step.libraries] as lib (lib)}
					<code>{lib}</code>
				{/each}
			</dd>
		{/if}
		{#if step.time_budget}
			<dt>Time</dt>
			<dd>{step.time_budget} s per test</dd>
		{/if}
		{#if step.needs.length}
			<dt>Judged on</dt>
			<dd>a machine with {step.needs.join(', ')}</dd>
		{/if}
	</dl>
	{#if step.kind === 'predictions'}
		<label>
			Predictions file
			<input type="file" name="file" accept=".npy" required />
		</label>
	{:else}
		{#key draftKey}
			<CodeEditor slug={draftKey} {starter} initial={failed?.code} />
		{/key}
		<label class="muted">
			or upload a .py file (replaces the code above)
			<input type="file" name="file" accept=".py,text/x-python" />
		</label>
	{/if}
	{#if failed?.message}<p class="error">{failed.message}</p>{/if}
	{#if refused}<p class="muted">{refused}</p>{/if}
	<button disabled={!!refused}>Submit</button>
</form>

<style>
	form {
		display: grid;
		gap: 0.75rem;
	}
	dl {
		display: grid;
		grid-template-columns: max-content 1fr;
		gap: 0.3rem 1rem;
		margin: 0;
	}
	dl :global(dt) {
		color: var(--muted);
	}
	dl :global(dd) {
		margin: 0;
	}
	label {
		display: grid;
		gap: 0.2rem;
		font-size: 0.85em;
	}
	.error {
		color: var(--bad);
		margin: 0;
	}
	p {
		margin: 0;
	}
	button {
		justify-self: start;
		font-weight: 600;
		padding: 0.5rem 1.75rem;
	}
</style>
