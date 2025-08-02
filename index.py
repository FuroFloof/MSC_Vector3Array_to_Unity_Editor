#!/usr/bin/env python3
"""
Batch-convert Vector3 JSON arrays (./in/*.json) to Unity GenericPropertyJSON
and save them as ./out/<same-name>.txt

Run:
    python index.py
"""

import json
import pathlib
from typing import List, Dict

# ────────────────────────────────────────────────────────────────────────────
ROOT       = pathlib.Path(__file__).parent.resolve()   # folder where this script lives
INPUT_DIR  = ROOT / "in"
OUTPUT_DIR = ROOT / "out"
FIELD_NAME = "StoredPositionsHead"                     # change for LHand / RHand, etc.
# ────────────────────────────────────────────────────────────────────────────

def to_unity_generic_property(vecs: List[Dict[str, float]], field_name: str) -> str:
    size = len(vecs)
    gpjson = {
        "name": field_name,
        "type": -1,
        "arraySize": size,
        "arrayType": "Vector3",
        "children": [
            {
                "name": "Array",
                "type": -1,
                "arraySize": size,
                "arrayType": "Vector3",
                "children": (
                    [{"name": "size", "type": 12, "val": size}] +
                    [
                        {
                            "name": "data",
                            "type": 9,
                            "children": [
                                {"name": "x", "type": 2, "val": v["x"]},
                                {"name": "y", "type": 2, "val": v["y"]},
                                {"name": "z", "type": 2, "val": v["z"]},
                            ],
                        }
                        for v in vecs
                    ]
                ),
            }
        ],
    }
    return "GenericPropertyJSON:" + json.dumps(gpjson, separators=(",", ":"))

def main() -> None:
    if not INPUT_DIR.exists():
        raise FileNotFoundError(f"Input directory '{INPUT_DIR}' does not exist")

    OUTPUT_DIR.mkdir(exist_ok=True)

    for json_path in INPUT_DIR.glob("*.json"):
        try:
            vecs = json.loads(json_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            print(f"[SKIP] {json_path.name} – invalid JSON ({e})")
            continue
        if not isinstance(vecs, list) or not all(isinstance(v, dict) for v in vecs):
            print(f"[SKIP] {json_path.name} – expected an array of {{x,y,z}} objects")
            continue

        unity_str = to_unity_generic_property(vecs, FIELD_NAME)
        out_path  = OUTPUT_DIR / f"{json_path.stem}.txt"
        out_path.write_text(unity_str, encoding="utf-8")

        print(f"[OK]   {json_path.name}  →  {out_path.name}")

    print("Done.")

if __name__ == "__main__":
    main()
