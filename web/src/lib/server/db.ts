import postgres from 'postgres';
import { env } from '$env/dynamic/private';

let client: postgres.Sql | null = null;

/** The shared connection pool, opened on first use so builds do not need the database. */
export function db(): postgres.Sql {
	if (!client) {
		if (!env.DATABASE_URL) throw new Error('DATABASE_URL is not set: copy web/.env.example to web/.env and fill it in.');
		client = postgres(env.DATABASE_URL, { max: 5, onnotice: () => {} });
	}
	return client;
}

/** Close the pool; open connections would otherwise keep the process alive after shutdown. */
export async function closeDb(): Promise<void> {
	if (client) {
		const c = client;
		client = null;
		await c.end({ timeout: 5 });
	}
}
