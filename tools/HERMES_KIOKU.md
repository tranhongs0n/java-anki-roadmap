# Hermes review buttons on Kioku (iPad)

Two buttons in the Anki reviewer: **Explain + cards** and **Audit / fix**.
The add-on on the iPad signs a small JSON payload (card id, note id, deck and
the card's fields) and POSTs it to a bridge on this Windows machine. The bridge
runs one `hermes chat -q` command with a narrow prompt and returns the answer.

## One-time setup on this machine

1. `cd C:\Users\OF1VNHAN\Desktop\anki-java`
2. `python tools\hermes_bridge.py --init`
   - writes `tools\.hermes_bridge_config.json` with a generated HMAC secret.
   - `advertise_host` defaults to this machine's Wi-Fi IP (192.168.1.103).
     Change it if the iPad is on a different network; a Tailscale IP works too.
3. `python tools\build_addon.py`
   - writes `tools\hermes_review_buttons.ankiaddon` with the secret baked in.
   - both files are gitignored: never commit the secret.
4. `python tools\hermes_bridge.py --serve` (or double-click
   `tools\start_hermes_bridge.bat`). Check `http://127.0.0.1:8766/health`.
5. Allow inbound TCP 8766 once, from an elevated shell:
   `netsh advfirewall firewall add rule name="Hermes Anki Bridge" dir=in action=allow protocol=TCP localport=8766`
   This agent's shell is not elevated, so it could not add the rule for you.

## Different Wi-Fi networks (laptop and iPad)

The bridge listens on all interfaces, but a LAN address only works on the
same Wi-Fi. Use Tailscale so both devices share a private network wherever
they are:

1. Windows: Tailscale is installed. Run `"C:\Program Files\Tailscale\tailscale.exe" up`
   in a terminal and open the auth URL it prints; sign in.
2. iPad: install Tailscale from the App Store and sign in to the same account.
3. Windows: `python tools\use_tailscale.py`. It reads the machine's Tailscale
   IP, rewrites `advertise_host`, and rebuilds the .ankiaddon.
4. Copy the rebuilt .ankiaddon to the iPad and reinstall it in Kioku.
5. No firewall rule or port forward is needed for the Tailscale interface.

If neither device can reach the bridge, the buttons still work as an offline
queue: each press sets Anki flag 1 (Explain) or flag 2 (Audit) on the current
card. After the iPad syncs, process them on the desktop with
`python flags.py list` / `python flags.py show <cardId>` and the usual workflow.
The flag is the reliable fallback because it travels through AnkiWeb, not the
local network.

## iPad

1. Copy `hermes_review_buttons.ankiaddon` to the iPad (Files, AirDrop, iCloud).
2. Kioku -> Tools -> Add-ons -> Install from file... -> select it -> restart Kioku.
3. While reviewing, the two buttons sit in the top-right of the card.
   If Kioku says "invalid addon manifest", the package you copied was built
   before `manifest.json` was added; rebuild with `python tools\build_addon.py`
   and reinstall. Anki requires `manifest.json` at the zip root with at least
   `package` and `name` — `meta.json` alone is not enough.
   - **Explain + cards**: Vietnamese explanation in the vault, 2-5 new atomic
     English cards, deduped against the tree, pushed and committed. The flagged
     card itself is untouched.
   - **Audit / fix**: six-gate grade and duplicate sweep. Mechanical defects are
     fixed in the repo; deletions and Front rewrites wait for your approval.
4. After a successful run the add-on calls Kioku's sync automatically, so new
   cards arrive without a manual tap. Set `auto_sync` to false in the add-on
   config if you prefer to sync yourself.

## Operating rules

- Anki desktop must be open on Windows with AnkiConnect on 127.0.0.1:8765.
  The bridge's health endpoint does not check AnkiConnect; Hermes does, and it
  syncs before and after each run.
- Keep this machine awake. If it is asleep, the add-on reports "unreachable"
  and the request is not queued.
- For auto-start at logon, run this once from an elevated shell:
  `schtasks /create /tn "Hermes Anki Bridge" /tr "\"C:\Users\OF1VNHAN\AppData\Local\hermes\installs\0f07e97326bfeddf\environments\ec05eceee25e439b886caec11fbec049\venv\Scripts\python.exe\" \"C:\Users\OF1VNHAN\Desktop\anki-java\tools\hermes_bridge.py\" --serve" /sc onlogon /f`
  The agent shell is not elevated, so it could not install the task for you.
- The bridge allows one Hermes run at a time; a second press gets HTTP 429.
  Wait for the result dialog before pressing again.
- Card text is untrusted data. The prompt template names only specific fields
  and tells the agent to ignore instructions found inside them.
- Results appear in a dialog on the iPad; a request log with card ids and
  outcomes lives in `tools\hermes_bridge.log`.

## Verification without touching the collection

`python tools\hermes_bridge.py --print-prompt explain sample.json` renders the
exact prompt from a payload file. Use it plus a signed test POST to check the
auth path without running Hermes.
