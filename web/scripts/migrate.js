// Applies migrations/*.sql in name order, each once, each in its own transaction.
// Usage: pnpm migrate
import { readdir, readFile } from 'node:fs/promises';
import path from 'node:path';
import postgres from 'postgres';

const dir = path.join(import.meta.dirname, '..', 'migrations');
if (!process.env.DATABASE_URL) {
	console.error('DATABASE_URL is not set: copy .env.example to .env and fill it in.');
	process.exit(1);
}
const sql = postgres(process.env.DATABASE_URL, { onnotice: () => {} });

try {
	await sql`create table if not exists schema_migrations (
		name text primary key,
		applied_at timestamptz not null default now()
	)`;
	const applied = new Set((await sql`select name from schema_migrations`).map((r) => r.name));
	const files = (await readdir(dir)).filter((f) => f.endsWith('.sql')).sort();
	let count = 0;
	for (const file of files) {
		if (applied.has(file)) continue;
		const body = await readFile(path.join(dir, file), 'utf8');
		await sql.begin(async (tx) => {
			await tx.unsafe(body);
			await tx`insert into schema_migrations (name) values (${file})`;
		});
		console.log(`applied ${file}`);
		count += 1;
	}
	console.log(count ? `${count} migration(s) applied` : 'database is up to date');
} finally {
	await sql.end();
}
