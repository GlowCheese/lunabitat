-- D-012: a written answer is graded by the model the learner picks on the submit page
-- ('sonnet' or 'hydrogen'); null for every other kind of submission.
alter table submissions add column grader text;

do $$
begin
	if exists (select 1 from pg_roles where rolname = 'lunabitat_worker') then
		grant select (grader) on submissions to lunabitat_worker;
	end if;
end $$;
