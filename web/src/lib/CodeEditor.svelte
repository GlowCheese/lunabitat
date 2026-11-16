<script lang="ts">
	import type { EditorView } from '@codemirror/view';
	import type { Attachment } from 'svelte/attachments';

	let { slug, starter, initial }: { slug: string; starter: string; initial?: string } = $props();

	// What the form submits. Starts from the code sent back after a failed submit, else the
	// template; once the editor loads, it holds the editor's text (a saved draft, if any).
	let code = $derived(initial ?? starter);
	let view: EditorView | null = null;

	const storageKey = () => `lunabitat:draft:${slug}`;

	function save(text: string) {
		try {
			localStorage.setItem(storageKey(), text);
		} catch {
			// storage unavailable: the draft just lives as long as the page
		}
	}

	function savedDraft(): string | null {
		try {
			return localStorage.getItem(storageKey());
		} catch {
			return null;
		}
	}

	// CodeMirror touches the DOM, so it is loaded and mounted only in the browser.
	const mount: Attachment<HTMLDivElement> = (node) => {
		let gone = false;
		import('$lib/editor').then(({ createEditor }) => {
			if (gone) return;
			const doc = initial ?? savedDraft() ?? starter;
			code = doc;
			view = createEditor(node, doc, (text) => {
				code = text;
				save(text);
			});
		});
		return () => {
			gone = true;
			view?.destroy();
			view = null;
		};
	};

	function reset() {
		if (view) view.dispatch({ changes: { from: 0, to: view.state.doc.length, insert: starter } });
		else {
			code = starter;
			save(starter);
		}
	}
</script>

<input type="hidden" name="code" value={code} />
<div class="editor" {@attach mount}></div>
<div class="row">
	<span class="muted">Draft saved in this browser · VS Code shortcuts (Ctrl+D, Alt+↑/↓, Ctrl+/, …)</span>
	<button type="button" class="secondary" onclick={reset}>Reset to template</button>
</div>

<style>
	.editor {
		min-height: 26rem;
	}
	.row {
		display: flex;
		justify-content: space-between;
		align-items: center;
		gap: 1rem;
		font-size: 0.85em;
	}
</style>
