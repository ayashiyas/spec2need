"""AI Shopping Memory + watchlist. Saved to disk ONLY after the user gives permission; otherwise it lives in the session.
This is a single-user local file. On a shared/hosted server set S2N_MEMORY=session so users never see each other."""
import copy
import json
import os
from pathlib import Path
from .config import ROOT

EMPTY = {"consent": False, "devices": [], "owned_types": [], "priorities": [], "purchases": [], "watch": {}}


def path():
    return Path(os.getenv("S2N_PROFILE", ROOT / "user_data" / "profile.json"))


def disk_allowed():
    return os.getenv("S2N_MEMORY", "file").lower() != "session"


def new_profile():
    return copy.deepcopy(EMPTY)


def load():
    if disk_allowed() and path().exists():
        try:
            return {**new_profile(), **json.loads(path().read_text(encoding="utf-8"))}
        except (ValueError, OSError):
            pass
    return new_profile()


def save(profile):
    """Write only with consent. Without consent, remove anything saved earlier."""
    if not disk_allowed():
        return
    if profile.get("consent"):
        path().parent.mkdir(parents=True, exist_ok=True)
        path().write_text(json.dumps(profile, indent=1), encoding="utf-8")
    else:
        path().unlink(missing_ok=True)


def forget(profile):
    profile.clear()
    profile.update(new_profile())
    save(profile)


def bought(profile, r, date):
    profile["purchases"].append({"product_id": r["product_id"], "name": r["name"], "type": r["type"],
                                 "price": r["price"], "date": date})
    if r["type"] not in profile["owned_types"]:
        profile["owned_types"].append(r["type"])
