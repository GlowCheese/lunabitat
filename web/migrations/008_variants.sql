-- F-011: a problem with variants is done on one variant per attempt, picked when the attempt
-- starts (one the learner has not seen, else the one seen longest ago). Its submissions name the
-- variant, so the judging machine checks the answer against that version of the problem.
alter table attempts add column variant integer;
alter table submissions add column variant integer;
create index attempts_variants on attempts (user_id, slug, variant) where variant is not null;

do $$
begin
	if exists (select 1 from pg_roles where rolname = 'lunabitat_worker') then
		grant select (variant) on submissions to lunabitat_worker;
	end if;
end $$;
