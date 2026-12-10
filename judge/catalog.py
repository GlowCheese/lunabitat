"""What the problem bank holds (D-013): a one-line-per-problem catalog, and a coverage map of the
syllabus (problems/syllabus/*.md, one file per subject, D-016), the topics and the one skill
vocabulary that problems declare, with each skill's prerequisites.

    judge.py catalog     slug, tier, rating, skills and gist of every problem
    judge.py coverage    per subject, topic and skill: how many problems, at which tiers and ratings, which ones
    judge.py verify      also fails when a problem lacks a gist or skills, uses a skill not in the syllabus,
                         or the syllabus itself is broken (an unknown prerequisite, a cycle, a missing gate)

All of it reads only frontmatter and the syllabus, so it stays small and fast however big the bank grows.
"""

from __future__ import annotations

import re
from pathlib import Path

TOPIC = re.compile(r"^## ([a-z0-9-]+) — (.+?)(?: · tier (\d))?\s*$")
META = re.compile(r"^(goal|read|gate): (.+)$")
SKILL = re.compile(r"^- ([a-z0-9-]+): (.+?)(?: · after: ([a-z0-9-]+(?:, [a-z0-9-]+)*))?$")
SHOWN_SLUGS = 6  # coverage lists at most this many problems per skill, then "+N"


def subject_files(folder: Path) -> list[Path]:
    """The subject files of the syllabus, CV (the destination) first, then by name."""
    files = sorted(folder.glob("*.md")) if folder.is_dir() else []
    return sorted(files, key=lambda f: (f.stem != "cv", f.stem))


def load_syllabus(folder: Path) -> tuple[list[dict], list[str]]:
    """The topics of every subject file, each {id, subject, title, tier, goal, read, gate,
    skills: {id: {"text", "after"}}}, and the format errors found: a malformed topic line, a skill
    outside a topic or listed twice, a block without a goal, a prerequisite that does not exist,
    a cycle of prerequisites."""
    topics: list[dict] = []
    errors: list[str] = []
    seen: dict[str, str] = {}
    for path in subject_files(folder):
        current = None
        for n, line in enumerate(path.read_text(encoding="utf8").splitlines(), 1):
            where = f"{path.name}:{n}"
            if m := TOPIC.match(line):
                if any(t["id"] == m[1] for t in topics):
                    errors.append(f"{where}: topic {m[1]} is listed twice")
                current = {"id": m[1], "subject": path.stem, "title": m[2], "tier": int(m[3]) if m[3] else None,
                           "goal": None, "read": None, "gate": None, "skills": {}, "where": where}
                topics.append(current)
            elif line.startswith("## "):
                errors.append(f"{where}: a topic line reads `## id — Title`, with ` · tier N` for CV")
                current = None
            elif current and (m := META.match(line)):
                if current["skills"]:
                    errors.append(f"{where}: `{m[1]}:` belongs before the block's skills")
                current[m[1]] = m[2].strip()
            elif current and (m := SKILL.match(line)):
                if m[1] in seen:
                    errors.append(f"{where}: skill {m[1]} is already in topic {seen[m[1]]}")
                seen[m[1]] = current["id"]
                current["skills"][m[1]] = {"text": m[2], "after": m[3].split(", ") if m[3] else []}
                if "after:" in m[2]:
                    errors.append(f"{where}: prerequisites read ` · after: a, b` at the end of the skill line")
    for t in topics:
        if t["tier"] is None and not t["goal"]:
            errors.append(f"{t['where']}: block {t['id']} needs a `goal:` line (or ` · tier N` if it is a CV topic)")
    skills = all_skills(topics)
    for s, info in skills.items():
        for a in info["after"]:
            if a not in skills:
                errors.append(f"skill {s}: prerequisite {a!r} is not a skill of the syllabus")
            elif a == s:
                errors.append(f"skill {s}: lists itself as a prerequisite")
    if cycle := _cycle(skills):
        errors.append(f"prerequisites go round in a cycle: {' → '.join(cycle)}")
    return topics, errors


def all_skills(topics: list[dict]) -> dict[str, dict]:
    return {s: info for t in topics for s, info in t["skills"].items()}


def _cycle(skills: dict[str, dict]) -> list[str] | None:
    """One cycle of prerequisites, as a path that comes back to its start, or None."""
    state: dict[str, int] = {}  # 1 on the current path, 2 done

    def visit(s: str, path: list[str]) -> list[str] | None:
        state[s] = 1
        for a in skills[s]["after"]:
            if a not in skills or a == s:
                continue
            if state.get(a) == 1:
                return path[path.index(a):] + [a]
            if state.get(a) is None and (c := visit(a, path + [a])):
                return c
        state[s] = 2
        return None

    for s in skills:
        if state.get(s) is None and (c := visit(s, [s])):
            return c
    return None


def skills_of(problem: dict) -> list[str]:
    s = problem.get("skills") or []
    return [s] if isinstance(s, str) else list(s)


YAML_INDICATORS = tuple("&*!|>%@`{?")


def unsafe_frontmatter(path: Path, name: str) -> list[str]:
    """Frontmatter lines that GitHub's YAML renderer rejects though the judge's own parser reads
    them: an unquoted value holding `: `, ending in `:`, or starting with a YAML indicator."""
    text = path.read_text(encoding="utf8")
    if not text.startswith("---\n"):
        return []
    out = []
    for n, line in enumerate(text[4:].partition("\n---\n")[0].splitlines(), 2):
        key, sep, value = line.partition(":")
        value = value.strip()
        if not sep or not value or value[0] in "\"'[":
            continue
        if ": " in value or value.endswith(":") or value.startswith(YAML_INDICATORS):
            out.append(f"{name}:{n}: quote the value of `{key.strip()}` with \"...\" so the frontmatter stays valid YAML (GitHub renders it)")
    return out


def wrapped_signature(statement: str, entry: str, name: str) -> list[str]:
    """A `def solve(` line whose parameters go on past the line: the web reads the signature from
    one line (signatureOf in web/src/lib/server/problems.ts), so the overview would show it cut off
    and the starter file would not compile."""
    out = []
    for n, line in enumerate(statement.splitlines(), 1):
        if f"def {entry}(" in line and ")" not in line.split(f"def {entry}(", 1)[1]:
            out.append(f"{name}: the `def {entry}(` signature (statement line {n}) must fit on one line; the web reads only that line")
    return out


def check(problems: list[dict], syllabus: Path, all_slugs: set[str] | None = None) -> list[str]:
    """Why each problem does not fit the catalog (no gist, no skills, a skill not in the syllabus),
    and what is wrong with the syllabus itself, including a block's gate that is no problem."""
    if not subject_files(syllabus):
        return []  # a problems folder without a syllabus (a test fixture) is not checked
    topics, errors = load_syllabus(syllabus)
    known = all_skills(topics)
    if all_slugs is not None:
        for t in topics:
            if t["gate"] and t["gate"] not in all_slugs:
                errors.append(f"{t['where']}: the gate of block {t['id']}, {t['gate']!r}, is not a problem")
    subjects = {f.stem for f in subject_files(syllabus)}
    for p in problems:
        subject = p.get("subject") or "cv"
        if subject not in subjects:
            errors.append(f"{p['slug']}: subject {subject!r} has no file in problems/syllabus/")
        elif subject == "cv" and p.get("tier") is None:
            errors.append(f"{p['slug']}: a CV problem needs a `tier:` (D-001)")
        elif subject != "cv" and p.get("tier") is not None:
            errors.append(f"{p['slug']}: tiers are for CV problems only (D-016); a {subject} problem has none")
        if not str(p.get("gist") or "").strip():
            errors.append(f"{p['slug']}: no `gist:` (one line: what the problem computes)")
        if not str(p.get("composer") or "").strip():
            errors.append(f"{p['slug']}: no `composer:` (the model that wrote it, e.g. Fable 5.2)")
        skills = skills_of(p)
        if not skills:
            errors.append(f"{p['slug']}: no `skills:` (ids from problems/syllabus/)")
        for s in skills:
            if s not in known:
                errors.append(f"{p['slug']}: skill {s!r} is not in the syllabus (problems/syllabus/)")
    return errors


def catalog(problems: list[dict]) -> str:
    """One line per problem, by tier then rating."""
    rows = sorted(problems, key=lambda p: (p.get("tier", 0), p.get("rating", 0), p["slug"]))
    lines = [f"# Catalog: {len(rows)} problems (slug · tier · rating · skills · gist)", ""]
    for p in rows:
        steps = f" · {len(p['checkpoints'])} checkpoints" if p.get("checkpoints") else ""
        lines.append(f"{p['slug']} · t{p.get('tier', '?')} · {p.get('rating', '?')}{steps} · "
                     f"{', '.join(skills_of(p)) or '-'} · {p.get('gist', '-')}")
    return "\n".join(lines)


def coverage(problems: list[dict], syllabus: Path) -> str:
    """Per subject and topic of the syllabus, each skill with the problems that train it; a skill
    with none is a gap. A block shows its gate, or that it has none yet."""
    topics, _ = load_syllabus(syllabus)
    by_skill: dict[str, list[dict]] = {}
    for p in problems:
        for s in skills_of(p):
            by_skill.setdefault(s, []).append(p)
    known = all_skills(topics)
    width = max((len(s) for s in known), default=10)
    gaps = sum(1 for s in known if s not in by_skill)
    lines = [f"# Coverage: {_n(len(problems), 'problem')}, {_n(len(known), 'skill')}, {gaps} with no problem yet", "",
             "skill · problems · tiers · ratings · which (a `-` row is a gap)"]
    subject = None
    for t in topics:
        if t["subject"] != subject:
            subject = t["subject"]
            lines += ["", f"# {subject}"]
        slugs = {p["slug"] for s in t["skills"] for p in by_skill.get(s, [])}
        tier = f" · tier {t['tier']}" if t["tier"] is not None else ""
        gate = "" if t["tier"] is not None else f" · gate {t['gate'] or '-'}"
        lines += ["", f"## {t['id']} — {t['title']}{tier}: {_n(len(slugs), 'problem')}{gate}"]
        for s in t["skills"]:
            ps = sorted(by_skill.get(s, []), key=lambda p: (p.get("tier", 0), p.get("rating", 0)))
            if not ps:
                lines.append(f"{s:<{width}}  -")
                continue
            tiers = ",".join(sorted({str(p.get("tier", "-")) for p in ps}))
            ratings = sorted(p.get("rating", 0) for p in ps)
            span = f"{ratings[0]}" if ratings[0] == ratings[-1] else f"{ratings[0]}–{ratings[-1]}"
            shown = ", ".join(p["slug"] for p in ps[:SHOWN_SLUGS]) + (f" +{len(ps) - SHOWN_SLUGS}" if len(ps) > SHOWN_SLUGS else "")
            lines.append(f"{s:<{width}}  {len(ps):>2} · t{tiers} · {span} · {shown}")
    unknown = sorted(s for s in by_skill if s not in known)
    if unknown:
        lines += ["", f"Not in the syllabus: {', '.join(unknown)}"]
    return "\n".join(lines)


def _n(k: int, word: str) -> str:
    return f"{k} {word}{'' if k == 1 else 's'}"
