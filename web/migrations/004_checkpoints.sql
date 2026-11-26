-- D-011: a problem may have several checkpoints; a submission answers one of them. A predictions
-- checkpoint is answered with an uploaded file (an .npy), not code.
alter table submissions add column checkpoint integer not null default 0;
alter table submissions add column upload bytea;
alter table submissions add column upload_name text;
create index submissions_progress on submissions (user_id, slug, checkpoint) where verdict = 'AC';

-- The judging machines (D-010) read these too.
do $$
begin
	if exists (select 1 from pg_roles where rolname = 'lunabitat_worker') then
		grant select (checkpoint, upload, upload_name) on submissions to lunabitat_worker;
	end if;
end $$;
