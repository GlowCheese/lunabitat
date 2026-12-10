-- D-012: written answers (`text` checkpoints) graded by an AI model against a public rubric.
-- `feedback` keeps the grader's points, comment and quote for each criterion; `ai_usage` keeps
-- what each grading cost, so the machines can stop at the monthly cap (AI_MONTHLY_BUDGET_USD).
alter table submissions add column feedback jsonb;

create table ai_usage (
	id serial primary key,
	submission_id integer references submissions (id) on delete set null,
	worker text,
	provider text,
	model text,
	prompt_tokens integer,
	completion_tokens integer,
	cost_usd double precision,
	created_at timestamptz not null default now()
);
create index ai_usage_created_at on ai_usage (created_at);

-- The judging machines (D-010) write these too.
do $$
begin
	if exists (select 1 from pg_roles where rolname = 'lunabitat_worker') then
		grant update (feedback) on submissions to lunabitat_worker;
		grant select, insert on ai_usage to lunabitat_worker;
		grant usage on sequence ai_usage_id_seq to lunabitat_worker;
	end if;
end $$;
