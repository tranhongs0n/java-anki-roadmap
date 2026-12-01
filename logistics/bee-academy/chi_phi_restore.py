"""Snapshot / restore the 'Chi phí theo chặng' study order.

    python chi_phi_restore.py snapshot   # record where every card sits now
    python chi_phi_restore.py status     # per-leaf counts
    python chi_phi_restore.py restore    # put every card back where it came from

The tree is Logistics::Bee Academy::Chi phí theo chặng with five leaves:
00 Tổng quan → 01 Khoản phí theo chặng → 02 Phụ phí & phát sinh →
03 Ai thu mỗi chặng → 04 Phân chia theo Incoterms.
changeDeck preserves scheduling and suspension, so nothing is re-added.
"""
import os, json, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "chi-phi-order-state.json")
ROOT = "Logistics::Bee Academy::Chi phí theo chặng"
LEAVES = ["00 Tổng quan", "01 Khoản phí theo chặng", "02 Phụ phí & phát sinh",
          "03 Ai thu mỗi chặng", "04 Phân chia theo Incoterms"]


def anki(a, p=None):
    q = urllib.request.Request("http://127.0.0.1:8765",
        data=json.dumps({"action": a, "version": 6, "params": p or {}}).encode(),
        headers={"Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(q, timeout=60))
    if r.get("error"):
        raise RuntimeError(str(r["error"])[:300])
    return r["result"]


def cards_in(deck):
    return anki("findCards", {"query": 'deck:"%s" -deck:"%s::*"' % (deck, deck)})


def snapshot():
    state = {}
    for leaf in LEAVES:
        deck = ROOT + "::" + leaf
        for cid in cards_in(deck):
            state[str(cid)] = {"deck": deck}
    json.dump(state, open(STATE, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("snapshot:", len(state), "cards in", len(LEAVES), "leaves ->", os.path.basename(STATE))


def status():
    total = 0
    for leaf in LEAVES:
        deck = ROOT + "::" + leaf
        n = len(cards_in(deck))
        total += n
        cfg = anki("getDeckConfig", {"deck": deck})
        print("%-4d %-32s cfg=%s" % (n, leaf, cfg["name"]))
    print("root-level:", len(cards_in(ROOT)), "| total:", total)


def restore():
    state = json.load(open(STATE, encoding="utf-8"))
    by = {}
    for cid, v in state.items():
        by.setdefault(v["deck"], []).append(int(cid))
    current = {str(c) for leaf in LEAVES for c in cards_in(ROOT + "::" + leaf)}
    missing = current - set(state)
    assert not missing, "untracked cards in tree: %s" % sorted(missing)[:10]
    for deck, ids in by.items():
        anki("changeDeck", {"cards": ids, "deck": deck})
    print("restored", len(state), "cards to", len(by), "decks")


if __name__ == "__main__":
    {"snapshot": snapshot, "status": status, "restore": restore}[sys.argv[1]]()
