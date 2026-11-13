import { marked } from 'marked';

/** Problem statements are our own files, so their HTML is trusted. */
export function renderMarkdown(source: string): string {
	return marked.parse(source, { async: false });
}
