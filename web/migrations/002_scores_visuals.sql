-- F-009: the score of a scored problem, {score, correct, total, need}.
-- F-008: pictures of the sample tests, as drawn by `judge.py run --artifacts` (files under DATA/visuals/<id>/).
alter table submissions add column score jsonb;
alter table submissions add column visuals jsonb;
