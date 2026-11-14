// Creates an account, or resets its password if it exists (F-006: no sign-up page).
// Usage: pnpm user:create <username>
import { createInterface } from 'node:readline';
import postgres from 'postgres';
import { hashPassword } from '../src/lib/server/password.js';

const username = process.argv[2];
if (!username || !/^[a-zA-Z0-9_.-]{2,32}$/.test(username)) {
	console.error('Usage: pnpm user:create <username>   (2–32 letters, digits, _ . -)');
	process.exit(1);
}
if (!process.env.DATABASE_URL) {
	console.error('DATABASE_URL is not set: copy .env.example to .env and fill it in.');
	process.exit(1);
}

/** @param {string} question */
function askHidden(question) {
	return new Promise((resolve) => {
		const rl = createInterface({ input: process.stdin, output: process.stdout, terminal: true });
		// Echo nothing while the password is typed.
		/** @type {any} */ (rl)._writeToOutput = (/** @type {string} */ s) => {
			if (s.startsWith(question)) process.stdout.write(question);
		};
		rl.question(question, (answer) => {
			rl.close();
			process.stdout.write('\n');
			resolve(answer);
		});
	});
}

const password = await askHidden('Password: ');
if (password.length < 8) {
	console.error('Use at least 8 characters.');
	process.exit(1);
}
if ((await askHidden('Repeat password: ')) !== password) {
	console.error('Passwords do not match.');
	process.exit(1);
}

const sql = postgres(process.env.DATABASE_URL, { onnotice: () => {} });
try {
	const hash = await hashPassword(password);
	const [row] = await sql`
		insert into users (username, password_hash) values (${username}, ${hash})
		on conflict (username) do update set password_hash = excluded.password_hash
		returning id, (xmax = 0) as created`;
	if (!row.created) await sql`delete from sessions where user_id = ${row.id}`;
	console.log(row.created ? `created user ${username}` : `reset the password of ${username} and signed out its sessions`);
} finally {
	await sql.end();
}
