"""The font archives already published, so a release does not rebuild fonts that did not change.

Each family has its own version (fonts/upstream.json), and its archive is named after it:
<File>-<version>.zip. A published version never changes, so a release of Twilight Theme takes the
archive of an earlier release when the family's version is the same, and a failure of the font
tools cannot stop a release that leaves the fonts alone.

    python fonts/scripts/published.py fetch DIR      download the current versions already published
    python fonts/scripts/published.py compare DIR    fail if a built font differs from them

fetch checks each archive against the SHA256SUMS.txt of its release. In a workflow it also sets
the output complete to true when every family is already published. compare fails when the fonts
changed and their version did not: the change would never reach a release. It needs fontTools, and
ignores only the date of the build.

fetch needs the GitHub CLI, gh, with GH_TOKEN or a signed-in account.
"""
import argparse
import io
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import upstream  # noqa: E402

BUILD = upstream.ROOT / "fonts" / "build"
REPOSITORY = os.environ.get("GITHUB_REPOSITORY", "iamdantz/twilight-theme")
SUMS = "SHA256SUMS.txt"


def archive_name(family):
    return f"{family['file']}-{family['version']}.zip"


def api(path, *options):
    """A GitHub API response. An error stops the script: it must not read as 'not published'."""
    return subprocess.run(["gh", "api", path, *options], check=True, capture_output=True).stdout


def releases():
    found, page = [], 1
    while True:
        batch = json.loads(api(f"repos/{REPOSITORY}/releases?per_page=100&page={page}"))
        found += [r for r in batch if not r["draft"]]
        if len(batch) < 100:
            return found
        page += 1


def download(asset):
    return api(f"repos/{REPOSITORY}/releases/assets/{asset['id']}", "-H", "Accept: application/octet-stream")


def fetch(out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    published, complete = releases(), True
    for family in upstream.load()["families"]:
        name = archive_name(family)
        for release in published:
            assets = {a["name"]: a for a in release["assets"]}
            if name in assets:
                break
        else:
            complete = False
            print(f"{name}: not published yet")
            continue
        if SUMS not in assets:
            sys.exit(f"{release['tag_name']} has {name} but no {SUMS}")
        data = download(assets[name])
        sums = dict(reversed(line.split()) for line in download(assets[SUMS]).decode().splitlines())
        if sums.get(name) != upstream.sha256(data):
            sys.exit(f"{name} of {release['tag_name']} does not match its {SUMS}")
        (out_dir / name).write_bytes(data)
        print(f"{name}: published in {release['tag_name']}")
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"complete={str(complete).lower()}\n")


def tables(data):
    """Every table of a font, without the date and the checksum that depends on it."""
    from fontTools.ttLib import TTFont
    font = TTFont(io.BytesIO(data), recalcTimestamp=False)
    found = {tag: font.getTableData(tag) for tag in font.keys() if tag not in ("GlyphOrder", "head")}
    head = vars(font["head"])
    found["head"] = {k: v for k, v in head.items() if k not in ("modified", "checkSumAdjustment")}
    return found


def compare(directory):
    from package import members
    failed = False
    for family in upstream.load()["families"]:
        path = directory / archive_name(family)
        if not path.exists():
            print(f"{path.name}: not published yet, nothing to compare")
            continue
        current = members(family)
        with zipfile.ZipFile(path) as z:
            old = {n.split("/", 1)[1]: z.read(n) for n in z.namelist()}
        # FONTLOG.txt covers both families, so an entry for one does not change the other.
        old.pop("FONTLOG.txt", None)
        current.pop("FONTLOG.txt", None)
        changed = sorted(old.keys() ^ current.keys())
        for rel in sorted(old.keys() & current.keys()):
            new = current[rel].read_bytes()
            same = old[rel] == new or (rel != "OFL.txt" and tables(old[rel]) == tables(new))
            if not same:
                changed.append(rel)
        if changed:
            failed = True
            print(f"FAIL {path.name}: {len(changed)} files differ from the published ones, such as {changed[0]}. "
                  f"Raise the version of {family['family']} in fonts/upstream.json.")
        else:
            print(f"ok   {path.name}: the build matches the published fonts")
    print("published fonts: " + ("FAIL" if failed else "ok"))
    return not failed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("fetch", "compare"))
    parser.add_argument("dir", type=Path)
    args = parser.parse_args()
    if args.command == "fetch":
        fetch(args.dir)
    else:
        sys.exit(0 if compare(args.dir) else 1)
