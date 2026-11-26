-- D-010: several machines judge. A machine claims a submission atomically, keeps a lease on it
-- with heartbeats, and its result counts only while it still holds that claim (attempt).

-- Small key/value facts the web publishes for the machines, e.g. the deployed git commit.
create table settings (
	key text primary key,
	value text not null,
	updated_at timestamptz not null default now()
);

-- Machines that judge, as they last reported themselves.
create table workers (
	name text primary key,
	caps text[] not null default '{}',
	commit text,
	busy_with integer,
	last_seen timestamptz not null default now()
);

-- What a submission needs from the machine (problem frontmatter `needs:`, e.g. {gpu}),
-- and who holds it while it runs.
alter table submissions add column needs text[] not null default '{}';
alter table submissions add column worker text;
alter table submissions add column attempt text;
alter table submissions add column lease_until timestamptz;

-- Pictures of a submission's sample tests (F-008). In the database, not on one machine's disk,
-- so any machine can write them and backups (M-004) include them.
create table submission_files (
	submission_id integer not null references submissions (id) on delete cascade,
	name text not null,
	data bytea not null,
	primary key (submission_id, name)
);

-- Wake the machines when a submission arrives or goes back to the queue.
create function notify_job() returns trigger language plpgsql as $$
begin
	if new.verdict = 'QUEUED' then
		perform pg_notify('lunabitat_jobs', new.id::text);
	end if;
	return new;
end $$;
create trigger submissions_notify after insert or update of verdict on submissions
	for each row execute function notify_job();
