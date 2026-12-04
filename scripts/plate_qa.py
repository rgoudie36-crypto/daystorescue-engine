"""Checklist runner for new painted plates.

    python scripts/plate_qa.py <images or folders...> --episode ep06 [--shotlist episodes/ep06-shots.yaml]
                               [--sheets out/qa/ep06] [--dup-threshold 10] [--no-import]

1. Letterbox bars: detected on each source image and trimmed.
2. Fit: centre-cropped to 16:9 and saved as plates/<episode>/<name>.jpg, 1280x720, JPEG quality 90.
3. Near-duplicates: perceptual (difference) hash; pairs closer than the threshold are flagged.
4. Contact sheets: one per chapter (from the shot list) for a visual check of what a script cannot judge:
   faces (none recognisable, never several close up), hand and finger counts, duplicated people,
   vehicles and places against their references, and stray text in the picture.

Exit status is 1 when something automatic fails (a duplicate pair, a plate the shot list names that is
missing), so it can gate a render. The manual checks are printed as a checklist next to the sheet paths.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from daystorescue.plates import contact_sheet, find_bars, import_plate, near_duplicates  # noqa: E402

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp"}
MANUAL = [
    "No recognisable face of a real person (hands, backs, silhouettes, wide shots only)",
    "Never several faces in close-up",
    "No duplicated people or faces; every hand has five fingers and belongs to someone",
    "Vehicles, gear and places match the references in the shot list",
    "No text, letters, logos or watermarks inside the picture",
]


def sources(args: list[str]) -> list[Path]:
    out: list[Path] = []
    for a in args:
        p = Path(a)
        if p.is_dir():
            out += sorted(q for q in p.iterdir() if q.suffix.lower() in IMAGE_EXT)
        elif p.suffix.lower() in IMAGE_EXT:
            out.append(p)
    return out


def chapter_groups(shotlist: Path | None, plates_dir: Path, episode: str) -> list[tuple[str, list[tuple[Path, str]]]]:
    """[(chapter, [(plate path, caption)])] in shot-list order; one group of everything without a shot list."""
    if shotlist is None:
        items = [(p, p.stem) for p in sorted(plates_dir.glob("*.jpg"))]
        return [(episode, items)]
    sl = yaml.safe_load(shotlist.read_text())
    chapters: dict[str, list[tuple[Path, str]]] = {}
    script_chapters = {}
    if sl.get("script"):
        from scripts.painted import parse_script  # noqa: E402  (same folder; imported lazily)
        _, script_chapters = parse_script((ROOT / sl["script"]).read_text())
    for n, fr in enumerate(sl["frames"], 1):
        if not fr.get("plate"):  # maps and source cards are drawn by the engine
            continue
        line = int(fr["line"])
        ch = "?"
        for start, c in sorted(script_chapters.items()):
            if line >= start:
                ch = c["name"]
        plate = ROOT / "plates" / f"{fr['plate']}.jpg"
        cap = f"{n:02d} L{line} {fr.get('beat', '')} · {fr['plate'].split('/')[-1]}"
        chapters.setdefault(ch, []).append((plate, cap))
    return list(chapters.items())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("images", nargs="*", help="new source images (or folders of them) to import")
    ap.add_argument("--episode", required=True, help="plates go to plates/<episode>/")
    ap.add_argument("--shotlist", type=Path)
    ap.add_argument("--sheets", type=Path, help="where to write contact sheets (default out/qa/<episode>)")
    ap.add_argument("--dup-threshold", type=int, default=10, help="hash bits (of 64) that count as a near-duplicate")
    ap.add_argument("--no-import", action="store_true", help="only check what is already in plates/<episode>/")
    ap.add_argument("--plates-root", type=Path, default=ROOT / "plates")
    a = ap.parse_args(argv)

    plates_dir = a.plates_root / a.episode
    failed = False
    print(f"# Plate QA: {a.episode}\n")
    srcs = sources(a.images)
    if srcs:
        print("## 1-2. Letterbox bars and fit")
        for src in srcs:
            if a.no_import:
                bars = find_bars(Image.open(src))
                print(f"- {src.name}: bars l/t/r/b = {bars} (not imported)")
                continue
            r = import_plate(src, plates_dir / f"{src.stem}.jpg")
            trimmed = "trimmed" if any(r["bars"]) else "none"
            print(f"- {src.name} {r['src_size'][0]}x{r['src_size'][1]}: bars l/t/r/b = {r['bars']} ({trimmed}) -> {r['dest']}")
        print()

    plates = sorted(plates_dir.glob("*.jpg"))
    print(f"## 3. Near-duplicates ({len(plates)} plates, threshold {a.dup_threshold}/64 bits)")
    dups = near_duplicates(plates, a.dup_threshold)
    for pa, pb, d in dups:
        print(f"- FLAG {Path(pa).name} ~ {Path(pb).name} (distance {d})")
    if not dups:
        print("- none")
    failed |= bool(dups)
    print()

    print("## 4. Contact sheets")
    sheets = a.sheets or ROOT / "out" / "qa" / a.episode
    groups = chapter_groups(a.shotlist, plates_dir, a.episode)
    for i, (ch, items) in enumerate(groups):
        missing = [p for p, _ in items if not p.exists()]
        for p in missing:
            print(f"- MISSING {p}")
        failed |= bool(missing)
        present = [(p, c) for p, c in items if p.exists()]
        if present:
            path = contact_sheet(present, sheets / f"{i:02d}-{_slug(ch)}.jpg", title=f"{a.episode} · {ch}")
            print(f"- {ch}: {path} ({len(present)} frames)")
    print("\nLook at each sheet and confirm:")
    for m in MANUAL:
        print(f"- [ ] {m}")
    print(f"\nAutomatic checks: {'FAILED' if failed else 'passed'}")
    return 1 if failed else 0


def _slug(s: str) -> str:
    return "".join(c.lower() if c.isalnum() else "-" for c in s).strip("-")[:40] or "all"


if __name__ == "__main__":
    sys.exit(main())
