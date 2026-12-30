"""Package the built fonts for a release.

For a version (the palette's, which must match the tag being released), writes into an output
directory:

- one archive per family, <File>-<font version>.zip, holding a folder of the same name with the
  variable, static and web fonts as built (variable/, ttf/, webfonts/), OFL.txt and FONTLOG.txt,
  and ICONS.txt for the family with icons: the SIL Open Font License and the licenses of the
  icons require the license and the copyright notices with every copy. The version is the
  family's own, from fonts/upstream.json. With --published, an archive that published.py found
  in an earlier release is copied as it is, and needs no build;
- SHA256SUMS.txt, the SHA-256 of each archive;
- notes.md, the version's section of CHANGELOG.md, as the release notes.

The Ligaturizer tool is not packaged: it is not needed to use the fonts.

    python fonts/scripts/package.py v1.20.0 dist/ [--published DIR]
"""
import argparse
import hashlib
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import upstream  # noqa: E402
from published import archive_name  # noqa: E402

ROOT = upstream.ROOT
BUILD = ROOT / "fonts" / "build"
FOLDERS = ("variable", "ttf", "webfonts")
NOTICES = (ROOT / "fonts" / "OFL.txt", ROOT / "fonts" / "FONTLOG.txt")
MORE_NOTICES = {"TwilightCrystalMono": (ROOT / "fonts" / "ICONS.txt",)}
FIXED = (2026, 1, 1, 0, 0, 0)  # every entry gets one timestamp, so the same build zips the same bytes


def notes(version):
    """The CHANGELOG section of a version, without its heading."""
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    m = re.search(rf"^## {re.escape(version)}\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not m:
        sys.exit(f"CHANGELOG.md has no section for {version}")
    return m.group(1).strip() + "\n"


def notices(family):
    return NOTICES + MORE_NOTICES.get(family["file"], ())


def members(family):
    """The files of a family's archive, by their path in it."""
    fonts = BUILD / family["file"] / "fonts"
    files = [p for folder in FOLDERS for p in sorted((fonts / folder).glob("*")) if p.is_file()]
    if not files:
        sys.exit(f"{family['family']} is not built")
    return {p.relative_to(fonts).as_posix(): p for p in files} | {p.name: p for p in notices(family)}


def archive(family, out_dir):
    path = out_dir / archive_name(family)
    found = members(family)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for rel, p in found.items():
            info = zipfile.ZipInfo(f"{path.stem}/{rel}", FIXED)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, p.read_bytes())
    return path, len(found) - len(notices(family))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("tag", help="the tag being released, v<version>")
    parser.add_argument("out", help="output directory")
    parser.add_argument("--published", type=Path, help="directory of archives fetched by published.py")
    args = parser.parse_args()
    version = json.loads((ROOT / "palette" / "twilight.json").read_text(encoding="utf-8"))["version"]
    if args.tag != f"v{version}":
        sys.exit(f"tag {args.tag} does not match the palette's version {version}")
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    sums = []
    for family in upstream.load()["families"]:
        earlier = args.published / archive_name(family) if args.published else None
        if earlier and earlier.exists():
            path = Path(shutil.copy(earlier, out_dir))
            print(f"{path.name}: as already published")
        else:
            path, count = archive(family, out_dir)
            print(f"{path.name}: {count} fonts, " + ", ".join(p.name for p in notices(family)))
        sums.append(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}")
    (out_dir / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")
    (out_dir / "notes.md").write_text(notes(version), encoding="utf-8")
    print(f"release {args.tag} in {out_dir}")


if __name__ == "__main__":
    main()
