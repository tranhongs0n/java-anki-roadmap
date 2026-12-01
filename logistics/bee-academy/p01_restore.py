"""Snapshot / restore the 'P01 Nền tảng lô hàng' leaf placement.

    python p03_restore.py snapshot   # record which leaf every card sits in
    python p03_restore.py status     # per-leaf counts
    python p03_restore.py restore    # put each card back in its recorded leaf

The pre-move placement (`Logistics::Bee Academy::P01 Nền tảng`, one flat 69-card deck) is
retired: its cards were split into these leaves by source slide, and 10 duplicates of new
cards were dropped before the move. Restoring therefore returns cards to the leaf snapshot,
not to the flat deck.
"""
import os, json, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "p01-deck-state.json")
ROOT = "Logistics::Bee Academy::P01 Nền tảng lô hàng"
LEAVES = ["00 Tổng quan", "01 Bốn dòng chảy & các bên", "02 Năm phương thức vận tải",
          "03 Container & thiết bị", "04 Loại xe vận chuyển", "05 Hạ tầng logistics",
          "06 Case & vai trò"]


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
    print("snapshot:", len(state), "cards ->", os.path.basename(STATE))


def status():
    total = 0
    for leaf in LEAVES:
        deck = ROOT + "::" + leaf
        n = len(cards_in(deck))
        total += n
        print("%-4d %-26s cfg=%s" % (n, leaf, anki("getDeckConfig", {"deck": deck})["name"]))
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
