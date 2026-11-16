/**
 * The code editor: CodeMirror 6 with Python highlighting and the VS Code shortcuts the owner uses.
 * Loaded only in the browser (CodeEditor.svelte imports it dynamically).
 */
import { copyLineDown, indentLess, indentMore, moveLineDown, moveLineUp, toggleComment } from '@codemirror/commands';
import { python } from '@codemirror/lang-python';
import { indentUnit } from '@codemirror/language';
import { selectNextOccurrence } from '@codemirror/search';
import { EditorSelection, EditorState, Prec } from '@codemirror/state';
import { EditorView, keymap, type Command } from '@codemirror/view';
import { basicSetup } from 'codemirror';

const INDENT = 4;

const leadingSpace = (text: string) => /^[ \t]*/.exec(text)?.[0] ?? '';

/** Ctrl+Enter / Ctrl+Shift+Enter: open a new line below / above, keeping the indentation. */
function insertLine(above: boolean): Command {
	return (view) => {
		const { state } = view;
		const spec = state.changeByRange((range) => {
			const line = state.doc.lineAt(range.head);
			const indent = leadingSpace(line.text);
			return above
				? { changes: { from: line.from, insert: indent + '\n' }, range: EditorSelection.cursor(line.from + indent.length) }
				: { changes: { from: line.to, insert: '\n' + indent }, range: EditorSelection.cursor(line.to + 1 + indent.length) };
		});
		view.dispatch(spec, { scrollIntoView: true, userEvent: 'input' });
		return true;
	};
}

/** Ctrl+Shift+Up / Down: add a cursor on the line above / below each cursor, at the same column. */
function addCursor(down: boolean): Command {
	return (view) => {
		const ranges = view.state.selection.ranges;
		const added = ranges
			.map((r) => view.moveVertically(EditorSelection.cursor(r.head, r.assoc, undefined, r.goalColumn), down))
			.filter((r, i) => r.head !== ranges[i].head);
		if (!added.length) return false;
		const all = [...ranges, ...added];
		view.dispatch({ selection: EditorSelection.create(all, all.length - 1), scrollIntoView: true });
		return true;
	};
}

/** Tab: indent the selected lines, or insert spaces up to the next indent stop. */
const tab: Command = (view) => {
	const { state } = view;
	if (state.selection.ranges.some((r) => !r.empty)) return indentMore(view);
	const spec = state.changeByRange((r) => {
		const n = INDENT - ((r.head - state.doc.lineAt(r.head).from) % INDENT);
		return { changes: { from: r.head, insert: ' '.repeat(n) }, range: EditorSelection.cursor(r.head + n) };
	});
	view.dispatch(spec, { scrollIntoView: true, userEvent: 'input' });
	return true;
};

const vscodeKeys = Prec.highest(
	keymap.of([
		{ key: 'Mod-Shift-d', run: copyLineDown, preventDefault: true },
		{ key: 'Mod-Shift-Enter', run: insertLine(true), preventDefault: true },
		{ key: 'Mod-Enter', run: insertLine(false), preventDefault: true },
		{ key: 'Mod-d', run: selectNextOccurrence, preventDefault: true },
		{ key: 'Alt-ArrowUp', run: moveLineUp },
		{ key: 'Alt-ArrowDown', run: moveLineDown },
		{ key: 'Mod-Shift-ArrowUp', run: addCursor(false), preventDefault: true },
		{ key: 'Mod-Shift-ArrowDown', run: addCursor(true), preventDefault: true },
		{ key: 'Mod-/', run: toggleComment, preventDefault: true },
		{ key: 'Mod-]', run: indentMore, preventDefault: true },
		{ key: 'Mod-[', run: indentLess, preventDefault: true },
		{ key: 'Tab', run: tab },
		{ key: 'Shift-Tab', run: indentLess }
	])
);

const look = EditorView.theme({
	'&': { height: '26rem', fontSize: '0.9em', border: '1px solid var(--border)', borderRadius: '4px', background: '#fff' },
	'&.cm-focused': { outline: '2px solid var(--accent)', outlineOffset: '-1px' },
	'.cm-scroller': { fontFamily: 'var(--mono)', lineHeight: '1.5' },
	'.cm-gutters': { background: '#f6f8fa', borderRight: '1px solid var(--border)' }
});

export function createEditor(parent: HTMLElement, doc: string, onChange: (text: string) => void): EditorView {
	return new EditorView({
		parent,
		state: EditorState.create({
			doc,
			extensions: [
				vscodeKeys,
				basicSetup,
				python(),
				indentUnit.of(' '.repeat(INDENT)),
				EditorState.tabSize.of(INDENT),
				look,
				EditorView.updateListener.of((u) => {
					if (u.docChanged) onChange(u.state.doc.toString());
				})
			]
		})
	});
}
