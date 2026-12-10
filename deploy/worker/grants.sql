-- What a judging machine (D-010) may do in the database: read and claim submissions, write
-- their results and pictures, and report itself. Applied by create-role.sh; safe to run again.
grant usage on schema public to lunabitat_worker;
grant select on settings to lunabitat_worker;
grant select, insert, update on workers to lunabitat_worker;
grant select (id, slug, code, checkpoint, upload, upload_name, verdict, needs, grader, variant, worker, attempt, lease_until, created_at),
	update (verdict, n_tests, failed_test, max_time, detail, tests, score, visuals, feedback, worker, attempt, lease_until)
	on submissions to lunabitat_worker;
grant select, insert, delete on submission_files to lunabitat_worker;
grant select, insert on ai_usage to lunabitat_worker;
grant usage on sequence ai_usage_id_seq to lunabitat_worker;
