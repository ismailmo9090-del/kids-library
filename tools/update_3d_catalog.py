#!/usr/bin/env python3
"""Add/refresh catalog entries for the transparent 3D renders.

Run from the repo root (or pass --root):

  python3 tools/update_3d_catalog.py [--root .] [--dry-run] [--allow-unmatched]

Scans assets/3d-renders/<category>/3d-render-<category>-<name>.webp and
upserts one catalog entry per render with type="3d-render" into
catalog.json + catalog.csv, then refreshes the marked 3D-renders section
of CATALOG.md (per-category counts table).

Creator / licence / licence_url are inherited from the matching 3D model
entry (assets/3d/<category>/3d-<category>-<name>.glb); source_url points
at that model file. Idempotent: existing 3d-render entries are removed
and rebuilt, so re-running after re-rendering picks up new sizes and
never duplicates. Render entries sit right after the 3d model block.

Aborts (writing nothing) if a render has no matching model entry, since
its licence would be unknown; --allow-unmatched skips those instead.
Note: there is no mango (aam) 3D model, hence no mango render; the tag
"aam" is deliberately not added to any other fruit.
"""
import argparse
import csv
import glob
import io
import json
import os
import re
import sys
from collections import Counter

# Extra search tags per render name, on top of the tags inherited from the
# model entry (which already carry most Hinglish: kutta, billi, gaay,
# haathi, sher, bandar, seb, kela, gaadi, cycle, jahaz, ped, kursi, ...).
EXTRA_TAGS = {
    "dog": ["puppy"], "cat": ["kitten"], "cow": ["bachhda"],
    "bus": ["school bus", "sawari"], "school-bus": ["sawari"],
    "bicycle": ["saikal"], "airplane": ["hawai jahaz", "plane"],
    "ship": ["samundari jahaz"], "sailboat": ["kashti"],
    "car": ["motor"], "taxi": ["peeli gaadi"], "tractor": ["khet"],
    "ambulance": ["aspataal"], "fire-truck": ["aag bujhane wali"],
    "police-car": ["police wali"], "race-car": ["race wali"],
    "motorcycle": ["bike"], "van": ["gaadi"], "truck": ["gaadi"],
    "apple": ["lal seb"], "banana": ["peela kela"],
    "strawberry": ["mithaas"], "donut": ["mithaas"], "avocado": ["phal"],
    "fridge": ["thanda"], "sofa": ["baithna"], "bed": ["sona"],
    "lamp": ["roshni"], "tv": ["television"], "tent": ["camping"],
    "panda": ["bhalu jaisa"], "penguin": ["barf"], "zebra": ["dhaari wala"],
    "tree": ["hara ped"], "flower": ["phool"],
}

SECTION_START = "<!-- 3d-renders:start (tools/update_3d_catalog.py) -->"
SECTION_END = "<!-- 3d-renders:end -->"


def render_entry(root, rel, models):
    """Build one catalog entry for a render file, or None if unmatched."""
    parts = rel.split("/")                      # assets/3d-renders/<cat>/<file>
    category, fname = parts[2], parts[3]
    prefix = f"3d-render-{category}-"
    name = fname[len(prefix):-len(".webp")] if fname.startswith(prefix) else fname[:-5]
    model_file = f"assets/3d/{category}/3d-{category}-{name}.glb"
    model = models.get(model_file)
    if model is None:
        return None, model_file
    tags = [t for t in model.get("tags", []) if t != "3d model"]
    for t in ["3d render", "render", "transparent", "tasveer", "photo"] \
            + EXTRA_TAGS.get(name, []):
        if t not in tags:
            tags.append(t)
    entry = {
        "file": rel,
        "type": "3d-render",
        "category": category,
        "title": f"{model['title']} (3D render)",
        "creator": model["creator"],
        "licence": model["licence"],
        "licence_url": model.get("licence_url", ""),
        "source_url": model_file,
        "tags": sorted(tags),
        "size_kb": round(os.path.getsize(os.path.join(root, rel)) / 1024, 1),
        "dimensions": "512x512",
        "format": "webp",
        "note": ("Transparent 512x512 WebP render of " + model_file +
                 " (tools/render_3d_icons.py); creator/licence inherited "
                 "from the model."),
    }
    return entry, model_file


def catalog_section(entries):
    counts = Counter(e["category"] for e in entries)
    total_kb = sum(e["size_kb"] for e in entries)
    lines = [
        SECTION_START,
        "",
        "## 3D renders (transparent WebP of every 3D model)",
        "",
        f"Total: **{len(entries)}** renders, 512x512 transparent WebP, "
        f"{total_kb / 1024:.1f} MB, in `assets/3d-renders/<category>/`. "
        "Each is a still render of the matching `assets/3d/` model "
        "(same creator/licence; `source_url` in the catalog points at the "
        "model file). Generator: `tools/render_3d_icons.py`; catalog "
        "refresh: `tools/update_3d_catalog.py`. "
        "Dhundo: `python3 tools/find.py \"3d kutta\"` / `\"render seb\"` / "
        "`\"3d-render bus\"`.",
        "",
        "| Category | Renders |",
        "|---|---|",
    ]
    for cat in sorted(counts):
        lines.append(f"| {cat} | {counts[cat]} |")
    lines += [f"| **Total** | **{len(entries)}** |", "", SECTION_END, ""]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=".", help="repo root (default: cwd)")
    ap.add_argument("--dry-run", action="store_true",
                    help="print what would change, write nothing")
    ap.add_argument("--allow-unmatched", action="store_true",
                    help="skip renders with no matching model entry")
    args = ap.parse_args()
    root = args.root

    with open(os.path.join(root, "catalog.json"), encoding="utf-8") as f:
        catalog = json.load(f)
    models = {e["file"]: e for e in catalog if e.get("type") == "3d"}

    rels = sorted(
        os.path.relpath(p, root).replace(os.sep, "/")
        for p in glob.glob(os.path.join(root, "assets/3d-renders/*/*.webp")))
    entries, unmatched = [], []
    for rel in rels:
        entry, model_file = render_entry(root, rel, models)
        (entries if entry else unmatched).append(entry or (rel, model_file))
    if unmatched:
        for rel, model_file in unmatched:
            print(f"UNMATCHED render {rel} (no catalog entry for {model_file})",
                  file=sys.stderr)
        if not args.allow_unmatched:
            print("Aborting, nothing written. Add the model to the catalog "
                  "first, or pass --allow-unmatched to skip these.",
                  file=sys.stderr)
            return 1

    old = [e for e in catalog if e.get("type") == "3d-render"]
    kept = [e for e in catalog if e.get("type") != "3d-render"]
    insert_at = max((i for i, e in enumerate(kept) if e.get("type") == "3d"),
                    default=len(kept) - 1) + 1
    new_catalog = kept[:insert_at] + entries + kept[insert_at:]
    counts = Counter(e["category"] for e in entries)
    print(f"3d-render entries: {len(old)} existing -> {len(entries)} "
          f"({', '.join(f'{c} {counts[c]}' for c in sorted(counts))}); "
          f"catalog total {len(catalog)} -> {len(new_catalog)}")
    if args.dry_run:
        print("Dry run: nothing written.")
        return 0

    # catalog.json: indent=1, raw UTF-8, no trailing newline (repo style,
    # verified round-trip) so the diff is only the inserted entries.
    with open(os.path.join(root, "catalog.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(new_catalog, indent=1, ensure_ascii=False))

    # catalog.csv: splice rows, don't regenerate. The file is CRLF and a
    # few hundred cells already drift from catalog.json (size rounding,
    # None vs ""); regenerating would rewrite every line and silently
    # "fix" that drift. Existing rows stay byte-identical; only the
    # 3d-render rows are removed/re-inserted after the last 3d row.
    csv_path = os.path.join(root, "catalog.csv")
    with open(csv_path, encoding="utf-8", newline="") as f:
        physical = f.read().splitlines(keepends=True)
    eol = "\r\n" if physical and physical[0].endswith("\r\n") else "\n"
    reader = csv.reader(physical)
    records = []  # (start_line, end_line, type) per CSV record
    fields = None
    prev = 0
    for row in reader:
        if fields is None:
            fields = row
            records.append((prev, reader.line_num, None))  # header
        else:
            records.append((prev, reader.line_num,
                            row[fields.index("type")] if row else ""))
        prev = reader.line_num
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=fields, lineterminator=eol,
                            extrasaction="ignore")
    for e in entries:
        row = {k: e.get(k, "") for k in fields}
        row["tags"] = ";".join(e.get("tags", []))
        writer.writerow(row)
    kept_records = [r for r in records if r[2] != "3d-render"]
    insert_after = max(i for i, r in enumerate(kept_records) if r[2] == "3d")
    out = []
    for i, (start, end, _type) in enumerate(kept_records):
        out.extend(physical[start:end])
        if i == insert_after:
            out.append(buf.getvalue())
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        f.write("".join(out))

    # CATALOG.md: replace the marked section, or append it at the end
    # (same place the learning-cards section lives).
    md_path = os.path.join(root, "CATALOG.md")
    with open(md_path, encoding="utf-8") as f:
        md = f.read()
    section = catalog_section(entries)
    pattern = re.compile(re.escape(SECTION_START) + r".*?" +
                         re.escape(SECTION_END) + r"\n?", re.S)
    if pattern.search(md):
        md = pattern.sub(section, md, count=1)
    else:
        md = md.rstrip("\n") + "\n\n" + section
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md)

    print("Wrote catalog.json, catalog.csv, CATALOG.md section.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
