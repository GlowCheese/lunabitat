# Syllabus

What Lunabitat trains, and the one vocabulary of skills that problems declare (D-013). It is one file per subject in `problems/syllabus/`: `cv.md` (computer vision, the destination) and the foundations it leans on (D-016): `linalg.md` (linear algebra). Every `skills:` entry in a `problem.md` (or `checkpoint.md`) must be a skill id from one of them, or `judge.py verify` fails. Add a skill there before a problem uses it. Rename one only together with every problem that uses it. Ids are unique across all subjects, so a skill can move between files without touching a problem.

`uv run judge/judge.py coverage` shows how many problems train each skill, so a skill with none is a gap waiting for a problem. `uv run judge/judge.py catalog` lists every problem on one line. How problems get written: `problems/AUTHORING.md`.

## Format

Parsed by `judge/catalog.py`. The subject id is the file name.

- `## id — Title` starts a topic. CV topics end with `· tier N`, the tier where the topic starts (D-001). A topic of another subject is a block (F-010): a few skills learnt together.
- A block's own lines, before its skills:
  - `goal: …` (required for a block): what the learner can do once the block is done.
  - `read: …`: where to read about it; Lunabitat has no lectures.
  - `gate: <slug>`: the problem that checks the whole block, once it is written.
- `- id: what it is` is a skill. It may end with `· after: a, b`: the skills to learn first, from any subject. Verify checks that every id exists and that the prerequisites have no cycle.
- Other lines are free text.
