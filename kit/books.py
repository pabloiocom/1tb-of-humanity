import csv
import fcntl
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parent / "Books"
library = root / "Readable books.zip"


def build():
    with (root / "index.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if library.exists():
            return
        if shutil.disk_usage(root).free < 17_000_000_000:
            sys.exit("Free 17 GB for the book index.")
        print(
            "Preparing books. This can take hours. Keep the drive connected.",
            flush=True,
        )
        tmp = root / "Readable books.zip.part"
        if tmp.is_symlink() or tmp.exists() and tmp.stat().st_nlink > 1:
            sys.exit("Unexpected link")
        with (
            zipfile.ZipFile(root / "txt-files.tar.zip") as archive,
            archive.open("txt-files.tar") as src,
            tarfile.open(fileobj=src, mode="r|", bufsize=1024**2) as tar,
            zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=2) as out,
        ):
            for item in tar:
                match = re.fullmatch(r"cache/epub/(\d+)/pg\1\.txt", item.name)
                if match and item.isfile():
                    with (
                        tar.extractfile(item) as f,
                        out.open("pg" + match[1] + ".txt", "w") as dst,
                    ):
                        shutil.copyfileobj(f, dst)
            if len(out.namelist()) < 50000:
                raise ValueError("Too few books")
            print(len(out.namelist()), "books", flush=True)
        with zipfile.ZipFile(tmp) as z:
            if z.testzip() is not None:
                raise ValueError("Damaged book")
        tmp.replace(library)


def search():
    with (root / "pg_catalog.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["Type"] == "Text"]
    while (
        term := input("Title, author or book number (Return to quit) > ")
        .strip()
        .casefold()
    ):
        hits = [
            r
            for r in rows
            if term == r["Text#"]
            or (
                not term.isdigit()
                and term in (r["Title"] + " " + r["Authors"]).casefold()
            )
        ]
        for r in hits[:20]:
            print(r["Text#"], r["Language"], r["Title"][:95], r["Authors"][:55])
        if not hits:
            print("Try a different spelling.")
            continue
        if not library.exists():
            print("Catalog only until Readable books.zip is ready.")
            continue
        n = input("Book number to open, or Return to search > ").strip()
        if not n.isdigit():
            continue
        with zipfile.ZipFile(library) as z:
            name = "pg" + n + ".txt"
            if name not in z.namelist():
                print("No text for this number.")
                continue
            p = Path(tempfile.mkdtemp(prefix="humanity-book-")) / name
            p.write_bytes(z.read(name))
            subprocess.run(["open", "-a", "TextEdit", str(p)])


if __name__ == "__main__":
    if "--build" in sys.argv:
        build()
    else:
        if (
            not library.exists()
            and input(
                "Prepare books now? Allow 17 GB and several hours. Type YES or press Return for catalog only > "
            ).strip()
            == "YES"
        ):
            build()
        search()
