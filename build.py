"""Build a portable library. Only uses Python 3.11+ and standard macOS tools."""

import argparse
import fcntl
import hashlib
import html
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
LABELS = {
    "chat": "Light chat • Qwen 0.8B and llama.cpp",
    "reference": "Kiwix and 12 coding manuals",
    "plus": "Qwen 9B chat • 16 GB RAM recommended",
    "wiki": "English Wikipedia with images and article search",
    "extras": "Speech, maps, books, translation, images and recovery kit",
    "research": "Archive • speech, OCR and embeddings",
    "large": "Archive • Qwen 27B and Gemma 31B",
    "ergo": "Archive • Amazon Ergo and draft model",
}
HOSTS = {"huggingface.co", "download.kiwix.org", "github.com", "files.pythonhosted.org"}
HOSTS.update(
    {
        "www.python.org",
        "argos-net.com",
        "www.gutenberg.org",
        "download.mapsforge.org",
        "repo.maven.apache.org",
        "download.visualstudio.microsoft.com",
        "codeload.github.com",
    }
)
EDITIONS = {
    "pocket": {"chat", "reference", "plus"},
    "essential": {"chat", "reference", "plus", "wiki"},
    "complete": set(LABELS),
}
LIVE = {
    "Extras/Maps/" + name + ".map"
    for name in "austria france germany italy portugal spain switzerland".split()
}
LIVE.update({"Extras/Books/pg_catalog.csv", "Extras/Books/txt-files.tar.zip"})
MARKER = "1TB of Humanity v1\n"


def catalog():
    items = json.loads((HERE / "catalog.json").read_text())
    seen = set()
    for x in items:
        name = x["path"]
        url = urlsplit(x["url"])
        if (
            not re.fullmatch(r"[A-Za-z0-9._/-]+", name)
            or any(k in ("", ".", "..") for k in name.split("/"))
            or name.split("/")[0]
            not in ("Tools", "Code", "Wikipedia", "Models", "Extras")
            or name.casefold() in seen
            or x["pack"] not in LABELS
            or x["bytes"] <= 0
            or not (
                name in LIVE
                and x["sha256"] is None
                and url.netloc in {"download.mapsforge.org", "www.gutenberg.org"}
                or re.fullmatch("[a-f0-9]{64}", x["sha256"] or "")
            )
            or url.scheme != "https"
            or url.netloc not in HOSTS
            or url.query
        ):
            raise ValueError(f"Invalid catalog entry {name}")
        seen.add(name.casefold())
    return items


def gb(n):
    return f"{n / 1e9:,.3f} GB"


def digest(path):
    with path.open("rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()


def safe(root, name):
    p = root
    for part in Path(name).parts:
        p = p / part
        if p.is_symlink() or (p.is_file() and p.stat().st_nlink > 1):
            raise ValueError(f"Refusing linked path {p}")
    return p


def check(p, item):
    if (
        not p.is_file()
        or p.stat().st_size != item["bytes"]
        or digest(p) != item["sha256"]
    ):
        raise ValueError(
            f"Check failed for {p}. Move the damaged file aside and try again."
        )


def live_version(root, item):
    """Keep replaceable, non-executable feeds separate from pinned software."""
    receipt = safe(root, item["path"] + ".version")
    if receipt.exists():
        info = json.loads(receipt.read_text())
        if not isinstance(info["bytes"], int) or not 0 < info["bytes"] < 30_000_000_000:
            raise ValueError("Invalid feed size")
        item["bytes"] = info["bytes"]
        if info.get("sha256"):
            if not re.fullmatch("[a-f0-9]{64}", info["sha256"]):
                raise ValueError("Invalid feed checksum")
            item["sha256"] = info["sha256"]
            return []
    else:
        headers = subprocess.check_output(
            ["curl", "-qfsSIL", "--proto", "=https", "--max-time", "60", item["url"]],
            text=True,
        )
        fields = dict(
            line.lower().split(": ", 1) for line in headers.splitlines() if ": " in line
        )
        size = int(fields.get("content-length", "0"))
        if not 0 < size < 30_000_000_000 or "last-modified" not in fields:
            raise ValueError("Feed size or date unavailable")
        info = {
            "bytes": size,
            "date": fields["last-modified"].title().replace("Gmt", "GMT"),
        }
        item["bytes"] = size
        publish(root, item["path"] + ".version", json.dumps(info))
    if not re.fullmatch(r"[A-Za-z0-9,: ]{12,48}", info["date"]):
        raise ValueError("Invalid feed date")
    return ["--header", "If-Unmodified-Since: " + info["date"]]


def seal_feed(root, item, part):
    if part.stat().st_size != item["bytes"]:
        raise ValueError("Incomplete feed")
    with part.open("rb") as src:
        head = src.read(70)
    if item["path"].endswith(".map"):
        valid = (
            head.startswith(b"mapsforge binary OSM")
            and int.from_bytes(head[28:36], "big") == item["bytes"]
        )
    elif item["path"].endswith(".csv"):
        valid = head.startswith(b"Text#,Type,Issued,Title,Language,Authors")
    else:
        with zipfile.ZipFile(part) as books:
            valid = "txt-files.tar" in books.namelist() and books.testzip() is None
    if not valid:
        raise ValueError("Unexpected map or book format")
    item["sha256"] = digest(part)
    publish(
        root,
        item["path"] + ".version",
        json.dumps(dict(bytes=item["bytes"], sha256=item["sha256"])),
    )


def transfer(root, item, verify=False):
    p = safe(root, item["path"])
    if verify and not item["sha256"]:
        raise ValueError("No saved checksum for this feed")
    extra = []
    if not item["sha256"]:
        p.parent.mkdir(parents=True, exist_ok=True)
        extra = live_version(root, item)
    if verify or p.exists():
        check(p, item)
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    part = safe(root, item["path"] + ".part")
    if not part.exists() or part.stat().st_size < item["bytes"]:
        subprocess.run(
            [
                "curl",
                "-q",
                "--fail",
                "--location",
                "--progress-bar",
                "--proto",
                "=https",
                "--proto-redir",
                "=https",
                "--connect-timeout",
                "30",
                "--speed-time",
                "120",
                "--speed-limit",
                "1024",
                "--continue-at",
                "-",
                "--max-filesize",
                str(max(65536, item["bytes"])),
                *extra,
                "--output",
                str(part),
                item["url"],
            ],
            check=True,
        )
    if item["sha256"]:
        check(part, item)
    else:
        seal_feed(root, item, part)
    if p.exists():
        raise FileExistsError(p)
    part.rename(p)


def publish(root, name, data, executable=False):
    dst = safe(root, name)
    with tempfile.NamedTemporaryFile(dir=root, delete=False) as t:
        t.write(data.encode())
    tmp = Path(t.name)
    tmp.chmod(0o755 if executable else 0o644)
    tmp.replace(dst)


def install_extras(root, entries):
    for sub in (
        "Extras",
        "Extras/Maps",
        "Extras/Maps/Viewer",
        "Extras/Recovery",
        "Tools/Speech",
    ):
        safe(root, sub).mkdir(exist_ok=True, parents=True)
    for name in (
        "apps.py",
        "books.py",
        "maps.zsh",
        "Maps/Viewer/Atlas.java",
        "Recovery/requirements.txt",
        "Offline extras.command",
        "Read text aloud.command",
        "Transcribe audio.command",
        "Tools/Speech/LICENSE-whisper.cpp.txt",
        "Tools/Speech/build-speech.sh",
    ):
        dest = (
            name
            if name.endswith(".command") or name.startswith("Tools/")
            else "Extras/" + name
        )
        publish(
            root,
            dest,
            (HERE / "kit" / Path(name).name).read_text(),
            name.endswith(".command"),
        )
    safe(root, "Tools/Speech/whisper-cli").chmod(0o755)
    for prefix, out in [
        ("Extras/Recovery/Wheels/", "Extras/Recovery/Wheels.sha256"),
        ("Extras/Maps/Viewer/", "Extras/Maps/Viewer/Java.sha256"),
    ]:
        publish(
            root,
            out,
            "".join(
                x["sha256"] + "  " + Path(x["path"]).name + chr(10)
                for x in entries
                if x["path"].startswith(prefix)
            ),
        )


def dashboard(entries, selected):
    groups = []
    for pack, label in LABELS.items():
        if pack not in selected:
            continue
        files = [x for x in entries if x["pack"] == pack]
        links = "".join(
            f'<li><a href="{x["path"]}">{html.escape(x["path"])}</a></li>'
            for x in files
        )
        groups.append(
            f"<details><summary>{html.escape(label)} · {gb(sum(x['bytes'] for x in files))}</summary><ul>{links}</ul></details>"
        )
    return (
        (HERE / "kit/index.html").read_text().replace("<!--FILES-->", "".join(groups))
    )


def finish(root, items, selected):
    entries = [x for x in items if x["pack"] in selected]
    if "extras" in selected:
        install_extras(root, entries)
    publish(
        root,
        "Check downloads.command",
        '#!/bin/zsh -f\ncd "${0:A:h}" || exit 1\nexec /usr/bin/shasum -a 256 -c SHA256SUMS\n',
        True,
    )
    publish(root, "START HERE.html", dashboard(entries, selected))
    for name in ("launch.py", "ask_wiki.py", "OFFLINE.txt", "LICENSE"):
        publish(root, name, (HERE / name).read_text())
    publish(root, "library.json", json.dumps(entries, indent=2))
    publish(
        root, "SHA256SUMS", "".join(f"{x['sha256']}  {x['path']}\n" for x in entries)
    )
    choices = [
        ("chat", "Light chat"),
        ("plus", "Better chat"),
        ("wiki", "Ask Wikipedia"),
    ]
    for pack, label in choices:
        if pack in selected:
            publish(
                root,
                label + ".command",
                '#!/bin/zsh -f\ncd "${0:A:h}" || exit 1\nexec python3 -I launch.py '
                + pack
                + "\n",
                True,
            )
    guide = "1TB OF HUMANITY  /  YOUR LIBRARY\n\n"
    for k in LABELS:
        if k in selected:
            guide += "  + " + LABELS[k] + "\n"
    guide += "\n" + (HERE / "OFFLINE.txt").read_text()
    if "extras" in selected:
        guide += (HERE / "kit/Guide.txt").read_text()
    publish(root, "READ ME FIRST.txt", guide)
    print(f"Checked {len(entries)} files. Open {root / 'READ ME FIRST.txt'}")


def main():
    if sys.version_info < (3, 11):
        sys.exit("Python 3.11 or newer required.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "folder", type=Path, help="existing parent folder on your chosen drive"
    )
    choices = parser.add_mutually_exclusive_group()
    choices.add_argument("--packs", nargs="+", choices=[*LABELS, "all"])
    choices.add_argument("--edition", choices=EDITIONS)
    mode = parser.add_mutually_exclusive_group()
    for option in ("menu", "plan", "verify"):
        mode.add_argument("--" + option, action="store_true")
    args = parser.parse_args()
    items = catalog()
    parent = args.folder.expanduser().resolve(strict=True)
    root = safe(parent, "Humanity")
    marker = safe(root, ".humanity")
    if root.exists() and (not marker.is_file() or marker.read_text() != MARKER):
        raise ValueError(
            "Humanity already exists and is not managed by this builder. Choose another folder."
        )
    index = safe(root, "library.json")
    old = set()
    if index.exists():
        previous = json.loads(index.read_text())
        for x in previous:
            if x["path"] in LIVE:
                src = next(i for i in items if i["path"] == x["path"])
                if (
                    not re.fullmatch("[a-f0-9]{64}", x["sha256"] or "")
                    or not isinstance(x["bytes"], int)
                    or not 0 < x["bytes"] < 30_000_000_000
                ):
                    raise ValueError("Invalid saved feed")
                src.update(bytes=x["bytes"], sha256=x["sha256"])
        if any(x not in items for x in previous):
            raise ValueError(
                "Different catalog version. Keep this library and choose a new destination."
            )
        old = {x["pack"] for x in previous}
    print("Destination", root)
    if sys.platform == "darwin":
        ram = int(subprocess.check_output(["sysctl", "-n", "hw.memsize"])) // 2**30
        print(
            f"{platform.machine()} • {ram} GB RAM • try "
            + ("Better chat" if ram >= 16 else "Light chat")
        )
    for k, label in LABELS.items():
        print(
            f"{k:11} {gb(sum(x['bytes'] for x in items if x['pack'] == k)):>12}  {label}"
        )
    edition = args.edition
    if args.menu:
        for i, (name, group) in enumerate(EDITIONS.items(), 1):
            print(
                i,
                name.title(),
                gb(sum(x["bytes"] for x in items if x["pack"] in group)),
            )
        answer = (
            input("Choose 1, 2 or 3, an edition name or custom packs [1] > ")
            .strip()
            .lower()
            or "1"
        )
        edition = dict(zip("123", EDITIONS)).get(answer, answer)
        packs = answer.split()
    else:
        packs = args.packs or ([] if args.verify else ["reference"])
    if edition in EDITIONS:
        packs = list(EDITIONS[edition])
    if "extras" in packs:
        packs = list(set(packs) | {"research", "reference"})
    if set(packs) - set(LABELS) - {"all"}:
        raise ValueError("Unknown pack. Use the names in the first column.")
    if args.verify and not old:
        raise ValueError(
            "No completed library here. Rerun the original build to resume."
        )
    selected = old | {"chat"} | (set(LABELS) if "all" in packs else set(packs))
    jobs = [x for x in items if x["pack"] in selected]
    # An interrupted build can have a newer feed than the size estimate.
    for item in jobs:
        if not item["sha256"] and safe(root, item["path"] + ".version").is_file():
            live_version(root, item)
    total = sum(x["bytes"] for x in jobs)
    remaining = total
    for x in jobs:
        path = safe(root, x["path"])
        part = safe(root, x["path"] + ".part")
        for f in (path, part):
            if f.exists():
                if not f.is_file() or f.stat().st_size > x["bytes"]:
                    raise ValueError(f"Unexpected file {f}")
                remaining -= f.stat().st_size
                break
    free = shutil.disk_usage(parent).free
    print(f"Selected {gb(total)} • remaining {gb(remaining)} • free {gb(free)}")
    if not args.verify:
        print("Included:", ", ".join(k for k in LABELS if k in selected))
    if "extras" in selected and not args.verify:
        print(
            "Maps and books are changing feeds. Sizes are estimates. Local hashes are recorded on download."
        )
    reserve = 250_000_000
    if (
        "extras" in selected
        and not safe(root, "Extras/Books/Readable books.zip").is_file()
    ):
        reserve = 17_000_000_000
    if args.plan:
        if free < remaining + reserve:
            print("Choose a larger drive or fewer packs before building.")
        return
    if not args.verify and free < remaining + reserve:
        raise ValueError(
            "Insufficient space including the working space reserve. Select fewer packs."
        )
    if not args.verify:
        print("Review model terms in README.md. Existing downloads will be checked.")
        if input("Type YES to build > ").strip() != "YES":
            return
    if not root.exists():
        root.mkdir()
        marker.write_text(MARKER)
    with marker.open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for i, x in enumerate(jobs, 1):
            if not os.path.samestat(marker.stat(), os.fstat(lock.fileno())):
                raise ValueError("Destination changed.")
            print(f"[{i}/{len(jobs)}] {x['path']}", flush=True)
            transfer(root, x, args.verify)
        if args.verify:
            print("All selected downloads passed SHA-256 verification.")
        else:
            finish(root, items, selected)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("Paused. Use the same folder and packs to continue.")
    except (
        ValueError,
        OSError,
        zipfile.BadZipFile,
        subprocess.CalledProcessError,
        EOFError,
    ) as error:
        sys.exit(
            f"Stopped. {error}\nKeep partial downloads and rerun with the same choices."
        )
