#!/usr/bin/env python3
"""Import the pinned S10+ TAR and build a candidate EROFS image."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import tarfile
import tempfile

PIN = "ae73cec04470a755c6cb4fb0861ad6b84424bc362aa09de0fc6377e8a39c1ef6"

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def name(raw):
    p = PurePosixPath(raw.lstrip("/"))
    if not p.parts or ".." in p.parts or p.parts[0] == ".git":
        raise ValueError("unsafe path: " + raw)
    return p.as_posix()

def index(t):
    entries, members = {}, {}
    for m in t:
        n = name(m.name)
        if n in entries:
            raise ValueError("duplicate: " + n)
        label = m.pax_headers.get("RHT.security.selinux") or m.pax_headers.get("SCHILY.xattr.security.selinux")
        if not label:
            raise ValueError("missing SELinux label: " + n)
        e = dict(path=n, mode=stat.S_IMODE(m.mode), uid=m.uid, gid=m.gid,
                 mtime=m.mtime, selinux=label)
        if m.isfile():
            e.update(type="file", size=m.size,
                     sha256=hashlib.file_digest(t.extractfile(m), "sha256").hexdigest())
        elif m.isdir():
            e.update(type="dir")
        elif m.issym():
            e.update(type="symlink", target=m.linkname)
        else:
            raise ValueError("unsupported TAR entry: " + n)
        entries[n], members[n] = e, m
    for n in entries:
        for parent in PurePosixPath(n).parents:
            if parent == PurePosixPath("."):
                continue
            if entries.get(parent.as_posix(), {}).get("type") != "dir":
                raise ValueError("non-directory or missing parent: " + n)
    return entries, members

def import_backup(archive, tree, manifest):
    if tree.exists() or manifest.exists():
        raise FileExistsError("refusing to overwrite tree or manifest")
    if digest(archive) != PIN:
        raise ValueError("TAR SHA256 differs from pinned recovered backup")
    with tarfile.open(archive) as t:
        entries, members = index(t)
        counts = {kind: sum(e["type"] == kind for e in entries.values())
                  for kind in ("file", "dir", "symlink")}
        if counts != {"file":1538, "dir":94, "symlink":188}:
            raise ValueError(counts)
        tree.mkdir(parents=True)
        for n, e in entries.items():
            if e["type"] == "dir":
                (tree/n).mkdir(parents=True, exist_ok=True)
        for n, e in entries.items():
            p = tree/n
            if e["type"] == "file":
                with p.open("xb") as out:
                    shutil.copyfileobj(t.extractfile(members[n]), out)
                if digest(p) != e["sha256"]:
                    raise ValueError("copy mismatch: " + n)
                p.chmod(0o755 if e["mode"] & 0o111 else 0o644)
            elif e["type"] == "symlink":
                p.symlink_to(e["target"])
        props = (tree/"build.prop").read_text()
        if "ro.product.vendor.model=SM-G975F" not in props or "ro.soc.model=Exynos 9820" not in props:
            raise ValueError("unexpected device")
        manifest.write_text(json.dumps({"source_sha256":PIN, "entries":list(entries.values())}, indent=2)+"\n")
        print(counts)

def pack(tree, entries, archive, allow):
    actual = {str((Path(d)/n).relative_to(tree)) for d, ds, fs in os.walk(tree, followlinks=False) for n in ds+fs}
    if actual != {e["path"] for e in entries}:
        raise ValueError("path inventory differs; review manifest deliberately")
    changed = []
    root = dict(path=".", type="dir", mode=0o755, uid=0, gid=0, mtime=0, selinux="u:object_r:vendor_file:s0")
    with tarfile.open(archive, "w", format=tarfile.PAX_FORMAT) as t:
        for e in [root]+entries:
            p = tree/e["path"]
            m = tarfile.TarInfo(e["path"])
            m.mode, m.uid, m.gid, m.mtime = e["mode"], e["uid"], e["gid"], e["mtime"]
            m.pax_headers["SCHILY.xattr.security.selinux"] = e["selinux"]
            if e["type"] == "dir":
                if not p.is_dir() or p.is_symlink():
                    raise ValueError(e["path"])
                m.type = tarfile.DIRTYPE
            elif e["type"] == "symlink":
                if not p.is_symlink() or os.readlink(p) != e["target"]:
                    raise ValueError(e["path"])
                m.type, m.linkname = tarfile.SYMTYPE, e["target"]
            elif e["type"] == "file":
                if not p.is_file() or p.is_symlink():
                    raise ValueError(e["path"])
                if digest(p) != e["sha256"]:
                    if not allow:
                        raise ValueError("changed: " + e["path"])
                    changed.append(e["path"])
                m.size = p.stat().st_size
                with p.open("rb") as f:
                    t.addfile(m, f)
                continue
            else:
                raise ValueError(e["type"])
            t.addfile(m)
    return changed

def build(args):
    if args.output.exists():
        raise FileExistsError(args.output)
    if args.partition_bytes <= 0:
        raise ValueError("provide actual vendor partition size")
    manifest = json.loads(args.manifest.read_text())
    if manifest["source_sha256"] != PIN:
        raise ValueError("unexpected baseline")
    entries = manifest["entries"]
    with tempfile.TemporaryDirectory() as temp:
        p = Path(temp)
        changed = pack(args.tree, entries, p/"vendor.tar", args.allow_changes)
        img = p/"vendor.img"
        subprocess.run(["mkfs.erofs","--tar=f","-zlz4hc,level=12",str(img),str(p/"vendor.tar")],check=True)
        if img.stat().st_size > args.partition_bytes:
            raise ValueError("image exceeds actual partition")
        out = p/"check"
        subprocess.run(["fsck.erofs","--no-preserve-owner","--no-preserve-perms","--extract="+str(out),str(img)],check=True)
        for e in entries:
            q = out/e["path"]
            if e["type"]=="file" and (q.is_symlink() or not q.is_file() or digest(q)!=digest(args.tree/e["path"])):
                raise ValueError("rebuilt content mismatch: "+e["path"])
            if e["type"]=="dir" and (q.is_symlink() or not q.is_dir()):
                raise ValueError("rebuilt directory mismatch: "+e["path"])
            if e["type"]=="symlink" and (not q.is_symlink() or os.readlink(q)!=e["target"]):
                raise ValueError("rebuilt symlink mismatch: "+e["path"])
        args.output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(img,args.output)
    report = dict(sha256=digest(args.output),bytes=args.output.stat().st_size,
                  changed=changed,content_verified=True,metadata_verified=False,runtime_tested=False)
    args.output.with_suffix(".report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report))

def main():
    a=argparse.ArgumentParser(description=__doc__)
    s=a.add_subparsers(dest="cmd",required=True)
    i=s.add_parser("import")
    i.add_argument("archive",type=Path)
    b=s.add_parser("build")
    b.add_argument("--partition-bytes",type=int,required=True)
    b.add_argument("--confirm-erofs",action="store_true",required=True,help="Confirm active boot fstab and kernel support EROFS")
    b.add_argument("--allow-changes",action="store_true")
    b.add_argument("--output",type=Path,default=Path("out/vendor.img"))
    for sub in (i,b):
        sub.add_argument("--tree",type=Path,default=Path("vendor"))
        sub.add_argument("--manifest",type=Path,default=Path("manifest.json"))
    args=a.parse_args()
    if args.cmd=="import":
        import_backup(args.archive,args.tree,args.manifest)
    else:
        build(args)

if __name__=="__main__":
    main()
