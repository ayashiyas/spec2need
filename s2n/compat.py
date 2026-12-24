"""Does a product fit the user's devices? Uses data/devices.json and the optional `connector` column."""
import json
from pathlib import Path


def load_devices(data_dir):
    p = Path(data_dir) / "devices.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def check(connector, owned, devices):
    """-> (fits, note). fits is False only when we KNOW no owned device can use it."""
    conns = {c.strip() for c in str(connector or "").split(";") if c.strip()}
    known = [d for d in owned if d in devices]
    if not conns or not known:
        return True, None
    match = [d for d in known if devices[d] in conns]
    if match:
        return True, f"Fits your {', '.join(match)} ({', '.join(sorted({devices[d] for d in match}))})."
    return False, f"Plug is {', '.join(sorted(conns))}; your devices use {', '.join(sorted({devices[d] for d in known}))}."
