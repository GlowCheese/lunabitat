<script lang="ts">
	import { onMount, tick } from 'svelte';

	let { slug, starter, initial }: { slug: string; starter: string; initial?: string } = $props();

	// Starts from the code sent back after a failed submit, else the template; a saved draft
	// replaces it on mount. Kept per problem in this browser, so switching tabs loses nothing.
	let code = $derived(initial ?? starter);

	const storageKey = () => `lunabitat:draft:${slug}`;

	function save() {
		try {
			localStorage.setItem(storageKey(), code);
		} catch {
			// storage unavailable: the draft just lives as long as the page
		}
	}

	onMount(() => {
		if (initial !== undefined) return;
		try {
			const saved = localStorage.getItem(storageKey());
			if (saved) code = saved;
		} catch {
			// ignore
		}
	});

	function oninput(event: Event & { currentTarget: HTMLTextAreaElement }) {
		code = event.currentTarget.value;
		save();
	}

	// Tab inserts four spaces (Python indentation) instead of leaving the editor.
	async function onkeydown(event: KeyboardEvent & { currentTarget: HTMLTextAreaElement }) {
		if (event.key !== 'Tab' || event.shiftKey || event.ctrlKey || event.metaKey || event.altKey) return;
		event.preventDefault();
		const area = event.currentTarget;
		const start = area.selectionStart;
		code = code.slice(0, start) + '    ' + code.slice(area.selectionEnd);
		save();
		await tick();
		area.selectionStart = area.selectionEnd = start + 4;
	}

	function reset() {
		code = starter;
		save();
	}
</script>

<textarea name="code" rows="28" spellcheck="false" wrap="off" value={code} {oninput} {onkeydown}></textarea>
<div class="row">
	<span class="muted">Your draft is saved in this browser. Tab inserts four spaces.</span>
	<button type="button" class="secondary" onclick={reset}>Reset to template</button>
</div>

<style>
	textarea {
		width: 100%;
		font-family: var(--mono);
		font-size: 0.9em;
		line-height: 1.5;
		tab-size: 4;
		white-space: pre;
		overflow-x: auto;
		resize: vertical;
	}
	.row {
		display: flex;
		justify-content: space-between;
		align-items: center;
		gap: 1rem;
		font-size: 0.85em;
	}
</style>
