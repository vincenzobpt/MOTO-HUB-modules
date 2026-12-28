#!/usr/bin/env python3
"""Validate every mini app under miniapps/files/ and write miniapps/index.json.

Usage:
    python3 tools/build_miniapp_index.py           # validate and write the index
    python3 tools/build_miniapp_index.py --check   # validate only, exit 1 on any problem

The name and the internet hosts are read from the zip's own miniapp.json, never typed by hand, so
the index cannot promise what the mini app does not do. The hand-written part is
miniapps/listing.json: author, version, kind, tags, licence, whether an OBD adapter is needed, description.

The rules mirror what the Mini apps module accepts at import (its docs/sandbox.md). The module
still validates whatever it is given: a zip that fails here would only have been refused on the phone.
"""
import hashlib
import json
import re
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MINIAPPS = ROOT / "miniapps"
FILES = MINIAPPS / "files"
PREVIEWS = MINIAPPS / "previews"
LISTING = MINIAPPS / "listing.json"
INDEX = MINIAPPS / "index.json"

KINDS = {"tool", "game"}
HOST = re.compile(r"^[A-Za-z0-9.-]+$")
MAX_ENTRIES, MAX_BYTES, MAX_MANIFEST, MAX_HOSTS = 300, 8 * 1024 * 1024, 64 * 1024, 20


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_zip(path, problems):
    """The mini app's name and hosts, or None when the module would refuse the zip."""
    app = path.stem
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", app) or len(app) > 40 or app == "ride":
        problems.append(f"{path.name}: the file name must be the id: a-z, 0-9 and single hyphens, 40 at most, not 'ride'")
        return None
    try:
        with zipfile.ZipFile(path) as z:
            infos = [i for i in z.infolist() if not i.filename.startswith("__MACOSX/")]
            names = {i.filename for i in infos}
            # One folder named after the id: the id a dash stores must not depend on how the zip was made.
            if f"{app}/index.html" not in names or any(not n.startswith(f"{app}/") for n in names):
                problems.append(f"{path.name}: everything must be inside one folder named '{app}', with its index.html")
                return None
            if len(z.infolist()) > MAX_ENTRIES or sum(i.file_size for i in z.infolist()) > MAX_BYTES:
                problems.append(f"{path.name}: more than {MAX_ENTRIES} entries or {MAX_BYTES} bytes unpacked")
                return None
            if any(len(n) > 200 or n.count("/") > 10 for n in names):
                problems.append(f"{path.name}: a path longer than 200 characters or deeper than 10 levels")
                return None
            manifest = {}
            if f"{app}/miniapp.json" in names:
                if z.getinfo(f"{app}/miniapp.json").file_size > MAX_MANIFEST:
                    problems.append(f"{path.name}: miniapp.json is over 64 KB")
                    return None
                manifest = json.loads(z.read(f"{app}/miniapp.json"))
    except (zipfile.BadZipFile, json.JSONDecodeError, UnicodeDecodeError) as error:
        problems.append(f"{path.name}: {error}")
        return None
    hosts = manifest.get("network", []) if isinstance(manifest, dict) else []
    if not isinstance(hosts, list) or len(hosts) > MAX_HOSTS or any(not isinstance(h, str) or not HOST.match(h) for h in hosts):
        problems.append(f"{path.name}: 'network' must be a list of at most {MAX_HOSTS} plain host names")
        return None
    name = manifest.get("name") if isinstance(manifest, dict) else None
    return {"name": name[:60] if isinstance(name, str) and name.strip() else app, "network": hosts}


def main():
    check = "--check" in sys.argv[1:]
    problems = []
    listing = json.loads(LISTING.read_text(encoding="utf-8"))
    previous = {}
    if INDEX.exists():
        previous = {e["id"]: e for e in json.loads(INDEX.read_text(encoding="utf-8"))["miniapps"]}
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    entries = []
    for path in sorted(FILES.glob("*.zip")):
        app = path.stem
        read = read_zip(path, problems)
        listed = listing.get(app)
        if listed is None:
            problems.append(f"{app}: not in miniapps/listing.json")
        if read is None or listed is None:
            continue
        missing = [k for k in ("author", "version", "kind", "description") if not isinstance(listed.get(k), str) or not listed[k].strip()]
        if missing or listed["kind"] not in KINDS:
            problems.append(f"{app}: listing.json needs author, version, description and a kind of {sorted(KINDS)}")
            continue
        if not isinstance(listed.get("tags", []), list) or any(not isinstance(t, str) for t in listed.get("tags", [])):
            problems.append(f"{app}: 'tags' must be a list of words")
            continue
        digest = sha256(path)
        old = previous.get(app, {})
        entry = {
            "id": app,
            "name": read["name"],
            "author": listed["author"],
            "description": listed["description"],
            "version": listed["version"],
            "kind": listed["kind"],
            "tags": listed.get("tags", []),
            "licence": listed.get("licence", ""),
            "requires": {"obd": bool(listed.get("obd", False))},
            "network": read["network"],
            "published": old.get("published", today),
            "updated": old.get("updated", today) if old.get("sha256") == digest else today,
            "path": f"miniapps/files/{path.name}",
            "sha256": digest,
            "bytes": path.stat().st_size,
        }
        preview = PREVIEWS / f"{app}.png"
        if preview.exists():
            entry["preview"] = f"miniapps/previews/{preview.name}"
            entry["previewSha256"] = sha256(preview)
        else:
            problems.append(f"{app}: no miniapps/previews/{app}.png")
        entries.append(entry)
    for app in listing:
        if not (FILES / f"{app}.zip").exists():
            problems.append(f"{app}: in listing.json but miniapps/files/{app}.zip is missing")
    for line in problems:
        print("PROBLEM", line)
    if problems:
        sys.exit(1)
    if not check:
        INDEX.write_text(json.dumps({"schema": 1, "miniapps": entries}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(entries)} mini apps" + ("" if check else f", wrote {INDEX.relative_to(ROOT)}"))


if __name__ == "__main__":
    main()
