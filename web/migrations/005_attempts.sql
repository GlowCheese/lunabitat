-- D-014: a multi-step problem is done in one attempt, a walk through its pages. Each checkpoint
-- is answered by submissions of that attempt (submissions.attempt_id) until one is AC; the
-- next checkpoint opens then. A one-step problem has no attempts. Not to be confused with
-- submissions.attempt, the token of a machine's claim on a submission (D-010).
create table attempts (
	id serial primary key,
	user_id integer not null references users (id) on delete cascade,
	slug text not null,
	-- How many checkpoints the problem had when the attempt began.
	checkpoints integer not null,
	started_at timestamptz not null default now(),
	-- Set when it ends: by the last checkpoint's AC, or when the user finishes early.
	finished_at timestamptz,
	-- AC; the verdict of the last submission on the checkpoint where it stopped (WA, TLE…);
	-- or UNFINISHED when that checkpoint had none.
	verdict text,
	stopped_at integer
);
create unique index attempts_one_open on attempts (user_id, slug) where finished_at is null;
create index attempts_user on attempts (user_id, id desc);

alter table submissions add column attempt_id integer references attempts (id) on delete cascade;
create index submissions_attempt on submissions (attempt_id, checkpoint, id) where attempt_id is not null;
