"""Publish an atomic static feed for clients without GitHub CLI."""

import base64
import hashlib
import json
from pathlib import Path

from validate import data, raw

site = Path("_site")
site.mkdir(exist_ok=True)


def envelope(payload):
    return {
        "version": data["version"],
        "digest": "sha256:" + hashlib.sha256(payload).hexdigest(),
        "body": base64.b64encode(payload).decode("ascii"),
    }


feed = envelope(raw)
if data["schema"] in (4, 5):
    catalog = dict(data, schema=4)
    catalog.pop("directorySources", None)
    legacy = dict(catalog, schema=2)
    del legacy["catalog"]
    feed = envelope(json.dumps(legacy, ensure_ascii=False).encode("utf8"))
    feed["catalogPackage"] = envelope(
        raw if data["schema"] == 4 else json.dumps(catalog, ensure_ascii=False).encode("utf8")
    )
    if data["schema"] == 5:
        feed["directoryPackage"] = envelope(raw)
(site / "feed.json").write_text(json.dumps(feed, ensure_ascii=False) + "\n", encoding="utf8")
(site / "hongputao-api.json").write_bytes(raw)
