"""What the problem bank holds (D-013): a one-line-per-problem catalog, and a coverage map of
problems/SYLLABUS.md, the topics and the one skill vocabulary that problems declare.

    judge.py catalog     slug, tier, rating, skills and gist of every problem
    judge.py coverage    per topic and skill: how many problems, at which tiers and ratings, which ones
    judge.py verify      also fails when a problem lacks a gist or skills, or uses a skill not in the syllabus

Both read only frontmatter, so they stay small and fast however big the bank grows.
"""

from __future__ import annotations

import re
from pathlib import Path

TOPIC = re.compile(r"^## ([a-z0-9-]+) — (.+?) · tier (\d)\s*$")
SKILL = re.compile(r"^- ([a-z0-9-]+): (.+)$")
SHOWN_SLUGS = 6  # coverage lists at most this many problems per skill, then "+N"


def load_syllabus(path: Path) -> tuple[list[dict], list[str]]:
    """The topics of SYLLABUS.md, each {id, title, tier, skills: {id: description}}, and the
    format errors found (a skill outside a topic, an id listed twice)."""
    topics: list[dict] = []
    errors: list[str] = []
    seen: dict[str, str] = {}
    for n, line in enumerate(path.read_text(encoding="utf8").splitlines(), 1):
        if m := TOPIC.match(line):
            if any(t["id"] == m[1] for t in topics):
                errors.append(f"{path.name}:{n}: topic {m[1]} is listed twice")
            topics.append({"id": m[1], "title": m[2], "tier": int(m[3]), "skills": {}})
        elif line.startswith("## "):
            errors.append(f"{path.name}:{n}: a topic line reads `## id — Title · tier N`")
        elif topics and (m := SKILL.match(line)):
            if m[1] in seen:
                errors.append(f"{path.name}:{n}: skill {m[1]} is already in topic {seen[m[1]]}")
            seen[m[1]] = topics[-1]["id"]
            topics[-1]["skills"][m[1]] = m[2]
    return topics, errors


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


def check(problems: list[dict], syllabus: Path) -> list[str]:
    """Why each problem does not fit the catalog: no gist, no skills, a skill not in the syllabus."""
    if not syllabus.is_file():
        return []  # a problems folder without a syllabus (a test fixture) is not checked
    topics, errors = load_syllabus(syllabus)
    known = {s for t in topics for s in t["skills"]}
    for p in problems:
        if not str(p.get("gist") or "").strip():
            errors.append(f"{p['slug']}: no `gist:` (one line: what the problem computes)")
        if not str(p.get("composer") or "").strip():
            errors.append(f"{p['slug']}: no `composer:` (the model that wrote it, e.g. Fable 5.2)")
        skills = skills_of(p)
        if not skills:
            errors.append(f"{p['slug']}: no `skills:` (ids from problems/SYLLABUS.md)")
        for s in skills:
            if s not in known:
                errors.append(f"{p['slug']}: skill {s!r} is not in problems/SYLLABUS.md")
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
    """Per topic of the syllabus, each skill with the problems that train it; a skill with none is a gap."""
    topics, _ = load_syllabus(syllabus)
    by_skill: dict[str, list[dict]] = {}
    for p in problems:
        for s in skills_of(p):
            by_skill.setdefault(s, []).append(p)
    width = max((len(s) for t in topics for s in t["skills"]), default=10)
    total = sum(len(t["skills"]) for t in topics)
    gaps = sum(1 for t in topics for s in t["skills"] if s not in by_skill)
    lines = [f"# Coverage: {_n(len(problems), 'problem')}, {_n(total, 'skill')}, {gaps} with no problem yet", "",
             "skill · problems · tiers · ratings · which (a `-` row is a gap)"]
    for t in topics:
        slugs = {p["slug"] for s in t["skills"] for p in by_skill.get(s, [])}
        lines += ["", f"## {t['id']} — {t['title']} · tier {t['tier']}: {_n(len(slugs), 'problem')}"]
        for s in t["skills"]:
            ps = sorted(by_skill.get(s, []), key=lambda p: (p.get("tier", 0), p.get("rating", 0)))
            if not ps:
                lines.append(f"{s:<{width}}  -")
                continue
            tiers = ",".join(sorted({str(p.get("tier", "?")) for p in ps}))
            ratings = sorted(p.get("rating", 0) for p in ps)
            span = f"{ratings[0]}" if ratings[0] == ratings[-1] else f"{ratings[0]}–{ratings[-1]}"
            shown = ", ".join(p["slug"] for p in ps[:SHOWN_SLUGS]) + (f" +{len(ps) - SHOWN_SLUGS}" if len(ps) > SHOWN_SLUGS else "")
            lines.append(f"{s:<{width}}  {len(ps):>2} · t{tiers} · {span} · {shown}")
    known = {s for t in topics for s in t["skills"]}
    unknown = sorted(s for s in by_skill if s not in known)
    if unknown:
        lines += ["", f"Not in the syllabus: {', '.join(unknown)}"]
    return "\n".join(lines)


def _n(k: int, word: str) -> str:
    return f"{k} {word}{'' if k == 1 else 's'}"
