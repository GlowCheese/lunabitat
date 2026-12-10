<script lang="ts">
	import type { Snippet } from 'svelte';
	import CodeEditor from '$lib/CodeEditor.svelte';
	import { DEFAULT_GRADER, GRADERS, isGrader } from '$lib/graders';

	type Step = { kind: 'code' | 'predictions' | 'text'; entry: string; libraries: string[]; time_budget: number | null; needs: string[] };

	let {
		step,
		draftKey,
		starter,
		failed,
		action,
		checkpoint,
		facts,
		rubric
	}: {
		step: Step;
		/** Where the editor keeps its draft (per problem, or per checkpoint). */
		draftKey: string;
		starter: string;
		/** What a refused submit sent back. */
		failed?: { message?: string; code?: string } | null;
		action?: string;
		/** The checkpoint this form answers, inside an attempt (D-014). */
		checkpoint?: number;
		facts?: Snippet;
		/** A text checkpoint's rubric (D-012): what the grader looks for. */
		rubric?: { html: string; need: number | null } | null;
	} = $props();

	// A written answer keeps a draft in the browser, like the code editor does.
	const draftStore = () => `lunabitat:draft:${draftKey}`;
	let text = $state('');
	$effect.pre(() => {
		if (step.kind !== 'text') return;
		let saved: string | null = null;
		try {
			saved = localStorage.getItem(draftStore());
		} catch {
			// storage unavailable
		}
		text = failed?.code ?? saved ?? '';
	});
	function keep() {
		try {
			localStorage.setItem(draftStore(), text);
		} catch {
			// storage unavailable: the draft lives as long as the page
		}
	}
	const words = $derived(text.trim() ? text.trim().split(/\s+/).length : 0);

	// The model that grades a written answer (D-012): the last one picked, remembered in the browser.
	let grader = $state<string>(DEFAULT_GRADER);
	$effect.pre(() => {
		if (step.kind !== 'text') return;
		try {
			const saved = localStorage.getItem('lunabitat:grader');
			if (isGrader(saved)) grader = saved;
		} catch {
			// storage unavailable: the default
		}
	});
	function keepGrader() {
		try {
			localStorage.setItem('lunabitat:grader', grader);
		} catch {
			// storage unavailable
		}
	}
</script>

{#if step.kind === 'text' && rubric}
	<section class="rubric">
		<h3>How it is graded</h3>
		<p class="muted">
			An AI model grades your answer against these criteria, quoting the passage that earned each one{#if rubric.need !== null}; you pass with {Math.round(rubric.need * 100)}% of the points{/if}.
			If its grade looks wrong, you can have it graded again.
		</p>
		<!-- eslint-disable-next-line svelte/no-at-html-tags -- rendered server-side from the problem's rubric.md -->
		{@html rubric.html}
	</section>
{/if}

<form method="POST" enctype="multipart/form-data" {action}>
	{#if checkpoint !== undefined}<input type="hidden" name="checkpoint" value={checkpoint} />{/if}
	<dl>
		{@render facts?.()}
		{#if step.kind === 'predictions'}
			<dt>Answer</dt>
			<dd>an .npy file of predictions for the test inputs (<code>np.save("predictions.npy", predictions)</code>)</dd>
		{:else if step.kind === 'text'}
			<dt>Answer</dt>
			<dd>written, in your own words (Markdown is fine), at most 20,000 characters</dd>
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
		{#if step.needs.length && step.kind !== 'text'}
			<dt>Judged on</dt>
			<dd>a machine with {step.needs.join(', ')}</dd>
		{/if}
	</dl>
	{#if step.kind === 'predictions'}
		<label>
			Predictions file
			<input type="file" name="file" accept=".npy" required />
		</label>
	{:else if step.kind === 'text'}
		<label>
			Your answer <span class="muted">· {words} words</span>
			<textarea name="code" rows="14" maxlength="20000" bind:value={text} oninput={keep} required></textarea>
		</label>
		<fieldset class="graders">
			<legend>Graded by</legend>
			{#each GRADERS as g (g.id)}
				<label class="choice"><input type="radio" name="grader" value={g.id} bind:group={grader} onchange={keepGrader} /> {g.label}</label>
			{/each}
		</fieldset>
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
	<button>Submit</button>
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
	textarea {
		width: 100%;
		font: inherit;
		line-height: 1.5;
		padding: 0.6rem;
		resize: vertical;
		box-sizing: border-box;
	}
	.rubric {
		margin-bottom: 1rem;
	}
	.graders {
		display: flex;
		gap: 1.25rem;
		flex-wrap: wrap;
		border: none;
		padding: 0;
		margin: 0;
		font-size: 0.9em;
	}
	.graders legend {
		color: var(--muted);
		padding: 0;
		margin-bottom: 0.2rem;
	}
	.choice {
		display: flex;
		gap: 0.35rem;
		align-items: center;
		font-size: 1em;
	}
	.rubric h3 {
		margin: 0 0 0.3rem;
		font-size: 1rem;
	}
	button {
		justify-self: start;
		font-weight: 600;
		padding: 0.5rem 1.75rem;
	}
</style>
