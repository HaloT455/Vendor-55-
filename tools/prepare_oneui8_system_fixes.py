#!/usr/bin/env python3
"""Offline candidate patches only: no ADB writes, no mount/flash, no input edits."""
import argparse
import difflib
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def camera(text):
    root = ET.fromstring(text)
    nodes = [n for n in root.iter() if n.get("name") == "BACK_TELE_CAMERA_ZOOM_LEVEL"]
    if len(nodes) != 1 or nodes[0].get("value") not in ("2.0", "3.0"):
        raise ValueError("Unknown camera feature mapping; review actual ROM")
    if nodes[0].get("value") == "2.0":
        return text
    pattern = r'(<local\b[^>]*\bname="BACK_TELE_CAMERA_ZOOM_LEVEL"[^>]*\bvalue=")3\.0(")'
    out, n = re.subn(pattern, r'\g<1>2.0\2', text)
    if n != 1:
        raise ValueError("Unexpected XML formatting")
    ET.fromstring(out)
    return out

def bixby(text):
    pattern = r'^(\s*key\s+703[ \t]+)(WINK|VOICE_ASSIST)(?=[ \t\r\n#]|$)'
    matches = list(re.finditer(pattern, text, re.M))
    rows = re.findall(r'^[ \t]*key[ \t]+703(?:[ \t]+.*)?$', text, re.M)
    if len(matches) != 1 or len(rows) != 1:
        raise ValueError("Missing, duplicate or unexpected key 703; inspect actual selected keylayout")
    return re.sub(pattern, r'\g<1>VOICE_ASSIST', text, flags=re.M)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--camera-xml", required=True, type=Path)
    p.add_argument("--keylayout", required=True, type=Path,
                   help="Actual selected input keylayout, not an assumed file")
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    items = []
    for name, path, fn in [("camera-feature.xml",args.camera_xml,camera),
                           ("keylayout.kl",args.keylayout,bixby)]:
        old = path.read_bytes().decode("utf-8")
        new = fn(old)
        items.append((name, old, new, path))
    args.output.mkdir(parents=True)
    report = []
    for name, old, new, path in items:
        (args.output/name).write_bytes(new.encode("utf-8"))
        (args.output/(name+".diff")).write_text("".join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile="original/"+name,tofile="candidate/"+name)))
        report.append(dict(file=name, source_sha256=sha(old), candidate_sha256=sha(new), changed=old!=new))
    (args.output/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))

if __name__ == "__main__":
    main()
