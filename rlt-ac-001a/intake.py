#!/usr/bin/env python3
"""RLT-AC-001A: verify the registered upstream source bytes; not a Lean proof audit."""
import argparse
import hashlib
import json
import pathlib
import re
import sys

PIN = "7f48fefaa2f12f599e6c4aa2be1ef39d5466122b"
BLOBS = {
    ".gitignore": "70307791dfd15bf079d5516e060deabb947937c6",
    "AUTHORS": "a5be73702b9e2e647e114363600c43390f2670cd",
    "ITree.lean": "3c932d6fb9fac3b11b3343f292c2c8c46e9ae143",
    "ITree/Basic.lean": "539bf3862f2d90b6bf17fcb2963a74639bd053c2",
    "ITree/EffectAlgebra.lean": "ecce7a14c10e43082e2cbf3d4e604c0a85ba08f2",
    "ITree/Monad.lean": "5618ebad01de16b34e81fbb5ba87a1b30e266cf7",
    "ITree/Utils.lean": "6081f4ffce52baa8476ee2edbdaa2935c50f700b",
    "LICENSE": "1a8bb309815433d16472f9b1a769bcb93b77ce84",
    "Paco.lean": "793f470c4aa4934854918e491e5b95565a4534dc",
    "Paco/Paco.lean": "4ff2c2de018c8b003baa3911ab44bbc135e14590",
    "Paco/PacoDefs.lean": "d9ed3f773b1d004b10791aa728c70991e9b4d416",
    "README.md": "1af30ba33178e394b9eb2075039d3be01536d4d3",
    "lakefile.toml": "4101f1dad135eb45192a7ba9160cd978ee6926fb",
    "lean-toolchain": "2afd38716ad6182657562d3dac3c98461c1385f2"
}
DECL = re.compile(r"^\s*(?:@\[[^\]\n]+\]\s*)?(?:(?:private|protected|noncomputable|public)\s+)*(?:theorem|lemma)\s+\S+", re.M)
MARK = re.compile(r"\b(?:sorry|admit|axiom|unsafe)\b")

def audit(root):
    files = {}
    for path, expected in BLOBS.items():
        data = (root / path).read_bytes()
        actual = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
        if actual != expected:
            raise ValueError(f"blob mismatch: {path}: {actual} != {expected}")
        files[path] = data.decode("utf-8")
    lean = {p: s for p, s in files.items() if p.endswith(".lean")}
    return {
        "status": "PASS",
        "scope": "registered source bytes and lexical inventory only",
        "upstream_pin": PIN,
        "matched_blobs": len(files),
        "lean_source_files": len(lean),
        "lean_source_lines": sum(len(s.splitlines()) for s in lean.values()),
        "declaration_pattern_hits": sum(len(DECL.findall(s)) for s in lean.values()),
        "marker_hits": sum(len(MARK.findall(s)) for s in lean.values()),
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=pathlib.Path)
    args = parser.parse_args()
    try:
        result = audit(args.root)
    except (OSError, UnicodeError, ValueError) as error:
        print(json.dumps({"status": "FAIL", "error": str(error)}, sort_keys=True))
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    sys.exit(main())
