import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { error } from '@sveltejs/kit';

const TYPES: Record<string, string> = { '.png': 'image/png', '.npz': 'application/octet-stream' };

/** A file from `dir`; `name` must already be checked against a strict pattern (no path parts). */
export async function sendFile(dir: string, name: string, opts: { download?: string; cache?: string } = {}): Promise<Response> {
	let body: Buffer;
	try {
		body = await readFile(path.join(dir, name));
	} catch {
		error(404, 'Not found');
	}
	const headers: Record<string, string> = {
		'content-type': TYPES[path.extname(name)] ?? 'application/octet-stream',
		'cache-control': opts.cache ?? 'private, max-age=3600'
	};
	if (opts.download) headers['content-disposition'] = `attachment; filename="${opts.download}"`;
	return new Response(new Uint8Array(body), { headers });
}
