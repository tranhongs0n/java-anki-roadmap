"""Two review buttons on Kioku: Explain (new atomic cards) and Audit (verdict).

Add-on package: hermes_review_buttons
All card text is sent to the desktop bridge as DATA; the agent prompt is built
on the desktop and never follows instructions found inside a card field.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import re
import threading
import time
import uuid
import urllib.error
import urllib.request

from aqt import gui_hooks, mw
from aqt.qt import QMessageBox, QTimer
from aqt.utils import tooltip

ACTIONS = ("explain", "audit")


def config() -> dict:
    cfg = {}
    try:
        cfg = mw.addonManager.getConfig(__name__) or {}
    except Exception:
        pass
    cfg.setdefault("bridge_url", "http://192.168.1.103:8766")
    cfg.setdefault("secret", "")
    cfg.setdefault("timeout_seconds", 900)
    cfg.setdefault("explain_label", "Explain + cards")
    cfg.setdefault("audit_label", "Audit / fix")
    cfg.setdefault("flag_explain", 1)
    cfg.setdefault("flag_audit", 2)
    cfg.setdefault("auto_sync", True)
    return cfg


def plain(value: object, limit: int = 2000) -> str:
    import html
    text = html.unescape(re.sub(r"<[^>]+>", " ", str(value or "")))
    return re.sub(r"\s+", " ", text).strip()[:limit]


def is_reviewer(context: object) -> bool:
    try:
        from aqt.reviewer import Reviewer
        return isinstance(context, Reviewer)
    except Exception:
        return False


def on_webview_will_set_content(web_content, context) -> None:
    if not is_reviewer(context):
        return
    cfg = config()
    explain = plain(cfg["explain_label"], 60).replace("'", "\\'")
    audit = plain(cfg["audit_label"], 60).replace("'", "\\'")
    web_content.head += """
<style>
#hermes-review-bar{position:fixed;top:4px;right:10px;z-index:99999;
  display:flex;gap:6px;font-family:inherit;}
#hermes-review-bar button{min-height:42px;padding:8px 12px;font-size:15px;
  border-radius:8px;border:1px solid #888;background:#2d5f8b;color:#fff;
  cursor:pointer;white-space:nowrap;}
#hermes-review-bar button.hermes-audit{background:#8b4a2d;}
#hermes-review-bar button:active{opacity:.7;}
</style>
"""
    web_content.body += """
<div id="hermes-review-bar">
  <button type="button" onclick="pycmd('hermes:explain')">%s</button>
  <button type="button" class="hermes-audit" onclick="pycmd('hermes:audit')">%s</button>
</div>
""" % (explain, audit)


def current_card(context):
    candidates = [getattr(context, "card", None)]
    try:
        candidates.append(getattr(mw.reviewer, "card", None))
    except Exception:
        pass
    for card in candidates:
        if card is None:
            continue
        if callable(card):
            try:
                card = card()
            except Exception:
                continue
        if card is not None:
            return card
    return None


def build_payload(action: str, card) -> dict:
    note = card.note()
    fields = {}
    try:
        for name, value in note.items():
            fields[name] = plain(value)
    except Exception:
        fields = {}
    try:
        deck = mw.col.decks.name(card.did)
    except Exception:
        deck = ""
    try:
        model = note.model().get("name", "")
    except Exception:
        model = ""
    return {
        "action": action,
        "card_id": str(card.id),
        "note_id": str(note.id),
        "deck": deck,
        "model": model,
        "front": fields.get("Front", ""),
        "back": fields.get("Back", ""),
        "extra": fields.get("Extra", ""),
        "source": fields.get("Source", ""),
        "fields": fields,
        "reps": getattr(card, "reps", 0),
        "client": "kioku",
        "request_id": uuid.uuid4().hex,
    }


def sync_now() -> None:
    """Pull the cards Hermes just pushed on Windows into this collection."""
    def run():
        try:
            if hasattr(mw, "unifiedSync"):
                mw.unifiedSync()
            elif hasattr(mw, "onSync"):
                mw.onSync()
            else:
                status("Hermes: tap Sync on the iPad to get new cards")
        except Exception as exc:
            status("Hermes sync failed: %s" % exc)
    try:
        mw.taskman.run_on_main(run)
    except Exception:
        QTimer.singleShot(0, run)


def report(text: str, then_sync: bool = False) -> None:
    def show():
        try:
            QMessageBox.information(mw, "Hermes", text[:4000])
        except Exception:
            tooltip(text[:200])
        if then_sync:
            sync_now()
    try:
        mw.taskman.run_on_main(show)
    except Exception:
        QTimer.singleShot(0, show)


def status(text: str) -> None:
    def show():
        try:
            tooltip(text)
        except Exception:
            pass
    try:
        mw.taskman.run_on_main(show)
    except Exception:
        QTimer.singleShot(0, show)


def queue_flag(action: str, card) -> None:
    """No route to the desktop: leave the Anki flag for the desktop pass."""
    cfg = config()
    flag = int(cfg.get("flag_explain" if action == "explain" else "flag_audit")
               or (1 if action == "explain" else 2))
    try:
        try:
            mw.col.set_user_flag_for_cards(flag, cids=[card.id])
        except TypeError:
            mw.col.set_user_flag_for_cards(flag, [card.id])
    except Exception as exc:
        report("Hermes unreachable and could not flag the card: %s" % exc)
        return

    def refresh():
        try:
            mw.reset()
        except Exception:
            pass
        status("Hermes: offline - flag %d queued for desktop sync" % flag)
    try:
        mw.taskman.run_on_main(refresh)
    except Exception:
        QTimer.singleShot(0, refresh)


def send(action: str, card) -> None:
    cfg = config()
    secret = cfg.get("secret", "")
    if not secret:
        queue_flag(action, card)
        return
    payload = build_payload(action, card)
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    ts = str(int(time.time()))
    signature = hmac.new(secret.encode("utf-8"), ts.encode("utf-8") + b"." + body,
                         hashlib.sha256).hexdigest()
    url = cfg["bridge_url"].rstrip("/") + "/" + action
    req = urllib.request.Request(url, data=body, method="POST", headers={
        "Content-Type": "application/json; charset=utf-8",
        "X-Timestamp": ts,
        "X-Signature": signature,
        "X-Request-ID": payload["request_id"],
    })
    status("Hermes: %s queued for card %s" % (action, payload["card_id"]))
    try:
        with urllib.request.urlopen(req, timeout=int(cfg["timeout_seconds"])) as resp:
            result = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 429:
            detail = exc.read().decode("utf-8", "replace")[:200]
            report("Hermes is busy on another card: %s" % detail)
        else:
            queue_flag(action, card)
        return
    except Exception:
        queue_flag(action, card)
        return
    answer = result.get("answer") or result.get("error") or "(no answer)"
    if not result.get("ok", False):
        answer = "Hermes reported a problem:\n" + answer
    report(answer, then_sync=bool(result.get("ok")) and bool(cfg.get("auto_sync", True)))


def on_js_message(handled, message, context):
    if not isinstance(message, str) or not message.startswith("hermes:"):
        return handled
    action = message.split(":", 1)[1].strip()
    if action not in ACTIONS:
        return (True, None)
    card = current_card(context)
    if card is None:
        status("Hermes: no current card")
        return (True, None)
    threading.Thread(target=send, args=(action, card), daemon=True).start()
    return (True, None)


gui_hooks.webview_will_set_content.append(on_webview_will_set_content)
gui_hooks.webview_did_receive_js_message.append(on_js_message)
