#!/usr/bin/env python3
"""Build hermes_review_buttons.ankiaddon with the generated bridge secret.

The generated config.json and .ankiaddon are gitignored: they contain the HMAC
secret. Copy the .ankiaddon to the iPad (Files / AirDrop) and install it in
Kioku via Tools > Add-ons > Install from file...
"""
from __future__ import annotations

import json
import zipfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
SOURCE = TOOLS / "hermes_review_buttons"
CONFIG = TOOLS / ".hermes_bridge_config.json"
OUTPUT = TOOLS / "hermes_review_buttons.ankiaddon"

cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
template = (SOURCE / "config.template.json").read_text(encoding="utf-8")
rendered = (template
            .replace("__HOST__", cfg["advertise_host"])
            .replace("__PORT__", str(cfg["port"]))
            .replace("__SECRET__", cfg["secret"]))
(SOURCE / "config.json").write_text(rendered, encoding="utf-8")

with zipfile.ZipFile(OUTPUT, "w", zipfile.ZIP_DEFLATED) as zf:
    for name in ("__init__.py", "manifest.json", "meta.json", "config.json"):
        zf.write(SOURCE / name, arcname=name)

print("wrote", OUTPUT)
print("bridge:", json.loads(rendered)["bridge_url"])
