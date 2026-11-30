"""Prepare immutable release inputs from the two exact verified CI archives."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import zipfile

SOURCE = "d94f843be54d0562db948e7285442feba2559c80"
OUTER = {
    "windows": "d3fa4f371f975cb4cc7f7c521cbde8670923957d0763691db276c819cb1e423f",
    "linux": "f1e6413440ebc2edbe081f5b253bf5663eaa938e3a354c970caf46589e271169",
}
PACKAGE = "quick-label_1.0.0_amd64.deb"
PACKAGE_HASH = "33b44b28296a68fa65d77c007905d298d66b13b84f46d4f2b41f8019c334c038"
UNSIGNED = "QuickLabel-1.0.0-Windows-x64-UNSIGNED.exe"
UNSIGNED_HASH = "8005da8094a0a9dd40776e61bd6b5faaa07172d5a0f4cd56ebd76486869a3fc5"
QT = {
    "qtbase-everywhere-src-6.12.0.tar.xz": "a951bd163c7b80fc6b8c88d7668fb56abf91c152373e13c10666763238131307",
    "qtsvg-everywhere-src-6.12.0.tar.xz": "e4ab39534ec97987b1b9b60ef7f4d3253d5912a69f8c713a01753174a4029331",
    "qtwayland-everywhere-src-6.12.0.tar.xz": "ae14d9bcf1bb3c300a3ab2e6a53f50284e5c6c966a4ac4cc5aedcb1bc74e4d02",
    "pyside-setup-everywhere-src-6.12.0.tar.xz": "099c1a597cf33c1b000e11cf68a0b82d216fb802bf81726efc720394f10c7751",
}
def digest(stream):
    h = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024*1024), b""):
        h.update(chunk)
    return h.hexdigest()
def require(value, message):
    if not value:
        raise ValueError(message)
def verify(path, platform):
    with path.open("rb") as stream:
        require(digest(stream) == OUTER[platform], f"{platform} outer archive hash mismatch")
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        require(len(names) == len(set(names)), "duplicate ZIP entries")
        require(all(Path(n).name == n and "\\" not in n for n in names), "unexpected archive path")
        require(z.testzip() is None, "archive CRC mismatch")
        manifest = json.loads(z.read("manifest.json"))
        require(manifest["source_commit"] == SOURCE and manifest["platform"] == platform, "wrong candidate")
        rows = manifest["files"]
        require(len(rows) == (14 if platform == "windows" else 12), "unexpected manifest count")
        require(set(names) == {"manifest.json"} | {r["name"] for r in rows}, "unlisted artifact")
        for r in rows:
            require(z.getinfo(r["name"]).file_size == r["bytes"], "manifest size mismatch")
            with z.open(r["name"]) as stream:
                require(digest(stream) == r["sha256"], "manifest hash mismatch: "+r["name"])
        for name, expected in QT.items():
            with z.open(name) as stream:
                require(digest(stream) == expected, "Qt source hash mismatch")
        name, expected = (UNSIGNED, UNSIGNED_HASH) if platform == "windows" else (PACKAGE, PACKAGE_HASH)
        with z.open(name) as stream:
            require(digest(stream) == expected, "package hash mismatch")
        print(f"{platform}: original archive, manifest, package and Qt source hashes PASS")
        return z.read("README.txt").replace(b"\r\n", b"\n")
def copy_member(z, name, target):
    with z.open(name) as src, target.open("xb") as dst:
        shutil.copyfileobj(src, dst)
def main():
    inp, out = map(Path, sys.argv[1:])
    win, linux = inp/"windows.zip", inp/"linux.zip"
    require(verify(win, "windows") == verify(linux, "linux"), "README content differs")
    out.mkdir()
    sources = out/"qt-sources"; sources.mkdir()
    with zipfile.ZipFile(linux) as z:
        copy_member(z, PACKAGE, out/PACKAGE)
        for name in (*QT, "SOURCE-MANIFEST.json"):
            copy_member(z, name, sources/name)
    print("Release staging contains the exact tested DEB and four verified Qt upstream source archives.")
    print("Windows signed ZIP must be separately provided; the unsigned ZIP is deliberately excluded.")
if __name__ == "__main__":
    main()
