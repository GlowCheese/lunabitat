import { Marked } from 'marked';
import markedKatex from 'marked-katex-extension';

// Statements may hold LaTeX: $…$ inline, $$…$$ on lines of their own (problems/AUTHORING.md).
// KaTeX renders it here, on the server, so pages need only its stylesheet (+layout.svelte).
// A formula KaTeX cannot parse shows in red instead of breaking the page. nonStandard: a formula may
// touch the text around it, as in "($x$)"; a literal dollar sign is written \$.
const md = new Marked(markedKatex({ throwOnError: false, nonStandard: true }));

/** Problem statements are our own files, so their HTML is trusted. */
export function renderMarkdown(source: string): string {
	return md.parse(source, { async: false }) as string;
}
