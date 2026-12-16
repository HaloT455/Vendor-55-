#!/usr/bin/env python3
import argparse
import collections
import hashlib
import json
import os
from pathlib import Path, PurePosixPath

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--tree", type=Path, default=Path("vendor"))
    p.add_argument("--manifest", type=Path, default=Path("manifest.json"))
    args = p.parse_args()
    manifest = json.loads(args.manifest.read_text())
    if manifest["source_sha256"] != "ae73cec04470a755c6cb4fb0861ad6b84424bc362aa09de0fc6377e8a39c1ef6":
        raise ValueError("Unexpected source SHA256")
    entries = manifest["entries"]
    expected = {}
    for e in entries:
        path = PurePosixPath(e["path"])
        if path.is_absolute() or ".." in path.parts or not path.parts or str(path) != e["path"] or str(path) in expected:
            raise ValueError("Invalid or duplicate path: " + e["path"])
        expected[str(path)] = e
    actual = {str((Path(d)/n).relative_to(args.tree)) for d, ds, fs in os.walk(args.tree, followlinks=False) for n in ds+fs}
    if actual != set(expected):
        raise ValueError("Missing: %r; extra: %r" % (set(expected)-actual, actual-set(expected)))
    counts = collections.Counter()
    for path, e in expected.items():
        q = args.tree/path
        if not e.get("selinux"):
            raise ValueError("Missing label: "+path)
        kind = e["type"]
        if kind == "file":
            if q.is_symlink() or not q.is_file() or q.stat().st_size != e["size"]:
                raise ValueError("File type/size differs: "+path)
            with q.open("rb") as f:
                if hashlib.file_digest(f,"sha256").hexdigest() != e["sha256"]:
                    raise ValueError("Hash differs: "+path)
        elif kind == "dir":
            if q.is_symlink() or not q.is_dir():
                raise ValueError("Directory differs: "+path)
        elif kind == "symlink":
            if not q.is_symlink() or os.readlink(q) != e["target"]:
                raise ValueError("Symlink differs: "+path)
        else:
            raise ValueError("Unknown type: "+kind)
        counts[kind] += 1
    print(json.dumps({"verified":True,"counts":counts,"runtime_tested":False,"image_metadata_verified":False},indent=2))

if __name__ == "__main__":
    main()
