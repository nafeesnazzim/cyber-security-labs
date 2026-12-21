#!/usr/bin/env python3
"""Regenerate progress views for the Self Study Journey portfolio.

Reads .portfolio/roadmap.json and every entry file in phase-*/week*-*/, then rewrites:
  - README.md          (only between <!-- PROGRESS:START --> and <!-- PROGRESS:END -->)
  - phase-*/README.md  (fully generated)
  - CHANGELOG.md       (fully generated journal log)

An entry is a markdown file named learn-<slug>.md or lab-<slug>.md (no dates: order comes from the roadmap)
inside a week folder, with YAML front matter. `title` is required, and the other keys in EXPECTED are
reported if they are missing.
A week is "complete" when it has at least one learn entry AND one lab entry.

Run from the repo root:  python3 .portfolio/build_index.py
"""
import json
import re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
ENTRY_RE = re.compile(r"^(learn|lab)-(.+)\.md$")
EXPECTED = ("title", "type", "section", "source", "tags")  # attack and tools are left out when empty
MAX_TECHNIQUES = 3  # shown per entry in the README table; the entry itself lists them all


def front_matter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    data = {}
    for line in m.group(1).splitlines() if m else []:
        if ":" not in line or line.startswith(" "):
            continue
        k, v = line.split(":", 1)
        v = v.strip().strip('"').strip("'")
        if v.startswith("[") and v.endswith("]"):
            v = [x.strip().strip('"').strip("'") for x in v[1:-1].split(",") if x.strip()]
        data[k.strip()] = v
    missing = [k for k in EXPECTED if k not in data]
    if "title" in missing:
        raise SystemExit(f"{path.relative_to(ROOT)}: front matter needs a title")
    if missing:
        print(f"Note: {path.relative_to(ROOT)} has no {', '.join(missing)}")
    return data


def collect(roadmap):
    weeks = []
    for p in roadmap["phases"]:
        for w in p["weeks"]:
            folder = ROOT / p["folder"] / w["folder"]
            entries = []
            if folder.is_dir():
                for f in sorted(folder.iterdir()):
                    m = ENTRY_RE.match(f.name)
                    if f.is_file() and m:
                        fm = front_matter(f)
                        entries.append({
                            "type": m.group(1),
                            "title": fm.get("title") or m.group(2).replace("-", " ").title(),
                            "attack": fm.get("attack") or [],
                            "tools": fm.get("tools") or [],
                            "path": f.relative_to(ROOT).as_posix(),
                        })
            types = {e["type"] for e in entries}
            status = "complete" if {"learn", "lab"} <= types else ("started" if entries else "not-started")
            weeks.append({"phase": p, "week": w, "entries": entries, "status": status,
                          "span": w["last"] - w["first"] + 1})
    return weeks


def collect_extra():
    """Entries under extra-practice/<set>/: practice outside the roadmap, listed in the CHANGELOG."""
    sets = []
    base = ROOT / "extra-practice"
    if not base.is_dir():
        return sets
    for d in sorted(base.iterdir()):
        if not d.is_dir():
            continue
        entries = []
        for f in sorted(d.iterdir()):
            m = ENTRY_RE.match(f.name)
            if f.is_file() and m:
                fm = front_matter(f)
                entries.append({
                    "type": m.group(1),
                    "title": fm.get("title") or m.group(2).replace("-", " ").title(),
                    "path": f.relative_to(ROOT).as_posix(),
                })
        if not entries:
            continue
        name = d.name.replace("-", " ").title()
        readme = d / "README.md"
        if readme.is_file():
            for line in readme.read_text(encoding="utf-8").splitlines():
                if line.startswith("# "):
                    name = line[2:].strip()
                    break
        sets.append({"name": name, "folder": d.relative_to(ROOT).as_posix(), "entries": entries})
    return sets


def week_label(w):
    return f"Week {w['first']}" if w["first"] == w["last"] else f"Weeks {w['first']}–{w['last']}"


ICON = {"complete": "✅", "started": "🟡", "not-started": "⬜"}


def link(path, from_dir=""):
    rel = path[len(from_dir) + 1:] if from_dir and path.startswith(from_dir + "/") else path
    return quote(rel)


def plural(n, one, many=None):
    return f"{n} {one if n == 1 else many or one + 's'}"


def technique_links(ids):
    links = [f"[{t}](https://attack.mitre.org/techniques/{t.replace('.', '/')}/)" for t in ids[:MAX_TECHNIQUES]]
    if len(ids) > MAX_TECHNIQUES:
        links.append(f"+{len(ids) - MAX_TECHNIQUES} more")
    return ", ".join(links) or "None"


def build_readme_block(roadmap, weeks):
    total = roadmap["total_weeks"]
    done = sum(x["span"] for x in weeks if x["status"] == "complete")
    active = [x for x in weeks if x["entries"]]
    entries = [e for x in weeks for e in x["entries"]]
    notes = sum(e["type"] == "learn" for e in entries)
    practical = sum(e["type"] == "learn" and bool(e["tools"]) for e in entries)

    def shield(label, msg, colour):
        esc = lambda s: quote(s.replace("-", "--").replace("_", "__"), safe="")
        return f"https://img.shields.io/badge/{esc(label)}-{esc(msg)}-{colour}"

    out = [f"![Entries]({shield('entries', str(len(entries)), '2ea44f')}) "
           f"![Weeks with entries]({shield('weeks with entries', f'{len(active)} of {total}', 'dbab09')})", "",
           f"**{plural(len(entries), 'entry', 'entries')} so far:** {plural(notes, 'set', 'sets')} of notes"
           f"{f' ({practical} with hands-on labs in them)' if practical else ''} and "
           f"{plural(len(entries) - notes, 'separate hands-on lab')}.", ""]
    for x in active:
        n = sum(e["type"] == "learn" for e in x["entries"])
        k = len(x["entries"]) - n
        h = sum(e["type"] == "learn" and bool(e["tools"]) for e in x["entries"])  # notes that used tools
        parts = ([plural(n, "set", "sets") + " of notes" + (f", {h} with hands-on labs" if h else "")] if n else []) + ([plural(k, "lab")] if k else [])
        title = x["week"]["title"][0].upper() + x["week"]["title"][1:]
        out.append(f"- **{week_label(x['week'])}** ({title}): {' and '.join(parts)}")
    status = f"{plural(done, 'week')} complete so far." if done else "No week is complete yet."
    out += ["", f"A week counts as complete once it has both notes and a separate lab. {status}", "",
            "| Phase | Weeks | Progress | Entries |", "|---|---|---|---|"]
    for p in roadmap["phases"]:
        pw = [x for x in weeks if x["phase"] is p]
        pent = sum(len(x["entries"]) for x in pw)
        rng = f"{pw[0]['week']['first']}–{pw[-1]['week']['last']}"
        bar = "".join(ICON[x["status"]] for x in pw)
        out.append(f"| [{p['number']}. {p['title']}]({quote(p['folder'])}/) | {rng} | {bar} | {pent} |")
    out += ["", "✅ complete · 🟡 started · ⬜ not started"]
    listed = list(reversed([e | {"wk": x} for x in weeks for e in x["entries"]]))
    if listed:
        out += ["", "### Entries, furthest along the roadmap first", "",
                "| Entry | Type | Week | ATT&CK |", "|---|---|---|---|"]
        for e in listed[:8]:
            kind = "Notes" if e["type"] == "learn" else "Lab"
            out.append(f"| [{e['title']}]({link(e['path'])}) | {kind} | {week_label(e['wk']['week'])} | {technique_links(e['attack'])} |")
    out += ["", "Every entry, including extra practice: [CHANGELOG.md](CHANGELOG.md)"]
    return "\n".join(out)


def build_phase_readme(p, weeks):
    pw = [x for x in weeks if x["phase"] is p]
    out = [f"# Phase {p['number']}: {p['title']}", "",
           "*Generated by `.portfolio/build_index.py`. Don't edit by hand.*", ""]
    if p["cert_alignment"]:
        out += [f"**🎓 Certification alignment:** {p['cert_alignment']}", ""]
    out += ["| Week | Topic | Status | Entries |", "|---|---|---|---|"]
    for x in pw:
        w = x["week"]
        ents = "<br>".join(f"[{'📘' if e['type']=='learn' else '🧪'} {e['title']}]({link(e['path'], p['folder'])})" for e in x["entries"]) or "None yet"
        topic = ("🔄 Checkpoint: " if w["checkpoint"] else "") + w["title"]
        out.append(f"| {week_label(w)} | {topic} | {ICON[x['status']]} | {ents} |")
    out += ["", "✅ complete · 🟡 started · ⬜ not started", "", "📘 learning notes · 🧪 hands-on lab", "", "[← Back to the overview](../README.md)"]
    return "\n".join(out) + "\n"


def build_changelog(weeks, extra=()):
    out = ["# Journal log", "",
           "Every entry added to this portfolio: roadmap entries furthest along first, then extra practice.",
           "*Generated by `.portfolio/build_index.py`.*", ""]
    for x in reversed(weeks):
        if not x["entries"]:
            continue
        out += ["", f"## Phase {x['phase']['number']}, {week_label(x['week'])}: {x['week']['title']}", ""]
        for e in x["entries"]:
            kind = "📘 Notes" if e["type"] == "learn" else "🧪 Lab"
            out.append(f"- {kind} · [{e['title']}]({link(e['path'])})")
    if extra:
        out += ["", "## Extra practice (outside the roadmap)"]
        for s in extra:
            out += ["", f"### [{s['name']}]({quote(s['folder'])}/)", ""]
            for e in s["entries"]:
                kind = "📘 Notes" if e["type"] == "learn" else "🧪 Lab"
                out.append(f"- {kind} · [{e['title']}]({link(e['path'])})")
    return "\n".join(out) + "\n"


def main():
    roadmap = json.loads((ROOT / ".portfolio/roadmap.json").read_text(encoding="utf-8"))
    weeks = collect(roadmap)
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    block = build_readme_block(roadmap, weeks)
    new, n = re.subn(r"(<!-- PROGRESS:START -->\n).*?(<!-- PROGRESS:END -->)",
                     lambda m: m.group(1) + block + "\n" + m.group(2), text, flags=re.S)
    if n != 1:
        raise SystemExit("README.md must contain exactly one PROGRESS:START/END marker pair")
    readme.write_text(new, encoding="utf-8")
    for p in roadmap["phases"]:
        d = ROOT / p["folder"]
        d.mkdir(exist_ok=True)
        (d / "README.md").write_text(build_phase_readme(p, weeks), encoding="utf-8")
    (ROOT / "CHANGELOG.md").write_text(build_changelog(weeks, collect_extra()), encoding="utf-8")
    done = sum(x["span"] for x in weeks if x["status"] == "complete")
    print(f"OK: {sum(len(x['entries']) for x in weeks)} entries, {done}/{roadmap['total_weeks']} weeks complete")


if __name__ == "__main__":
    main()
