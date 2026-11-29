#!/usr/bin/env python3
"""Point the bridge and the Kioku add-on at this machine's Tailscale IP.

Run after Tailscale is signed in on BOTH machines:
  python tools\\use_tailscale.py
It rewrites advertise_host in the gitignored bridge config and rebuilds the
.ankiaddon. Reinstall the rebuilt .ankiaddon on the iPad.
"""
from __future__ import annotations

import runpy
import subprocess
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
CONFIG = TOOLS / ".hermes_bridge_config.json"
TAILSCALE_EXE = Path(r"C:\Program Files\Tailscale\tailscale.exe")

if not TAILSCALE_EXE.exists():
    sys.exit("Tailscale is not installed on this machine.")

if not CONFIG.exists():
    sys.exit("Run `python tools/hermes_bridge.py --init` first.")

result = subprocess.run(
    [str(TAILSCALE_EXE), "ip", "-4"],
    capture_output=True, text=True, timeout=30,
)
ip = result.stdout.strip().splitlines()
if result.returncode != 0 or not ip or not ip[0].strip():
    sys.exit("No Tailscale IP yet. Sign in first: `tailscale up` on Windows and Tailscale on the iPad.")

address = ip[0].strip()
cfg = CONFIG.read_text(encoding="utf-8")
import json
data = json.loads(cfg)
data["advertise_host"] = address
CONFIG.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
print("advertise_host =", address)
runpy.run_path(str(TOOLS / "build_addon.py"))
