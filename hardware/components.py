"""Check all exact stock component identities; no vendor bytes are exported."""
import hashlib
import json
from pathlib import Path
REFERENCE=json.loads(Path(__file__).with_name("stock_components.json").read_text())
def inventory(components,reference=REFERENCE):
    expected={c["name"]:c for c in reference["components"]}
    if len(expected)!=len(reference["components"]): raise ValueError("duplicate reference")
    seen=set()
    for c in components:
        if c.name in seen or c.name not in expected: raise ValueError("unexpected component")
        seen.add(c.name)
        spec=expected[c.name]
        if (c.type_id!=spec["type_id"] or len(c.payload)!=spec["bytes"] or
                hashlib.sha256(c.payload).hexdigest()!=spec["sha256"]):
            raise ValueError("component identity mismatch")
    if seen!=set(expected): raise ValueError("missing component")
    return sorted(seen)
