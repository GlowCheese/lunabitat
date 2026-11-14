create table users (
	id serial primary key,
	username text not null unique,
	password_hash text not null,
	created_at timestamptz not null default now()
);

-- Only the SHA-256 of the session token is stored.
create table sessions (
	token_hash text primary key,
	user_id integer not null references users (id) on delete cascade,
	created_at timestamptz not null default now(),
	expires_at timestamptz not null
);
create index sessions_user_id on sessions (user_id);

create table submissions (
	id serial primary key,
	user_id integer not null references users (id) on delete cascade,
	slug text not null,
	code text not null,
	created_at timestamptz not null default now(),
	verdict text not null default 'QUEUED',
	n_tests integer,
	failed_test integer,
	max_time double precision,
	detail text,
	tests jsonb
);
create index submissions_user_id on submissions (user_id, id desc);
create index submissions_pending on submissions (id) where verdict in ('QUEUED', 'RUNNING');
