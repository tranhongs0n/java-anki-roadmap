"""Undo the Incoterms deck move: return each card to its original deck.

    python incoterms_restore.py status
    python incoterms_restore.py restore

changeDeck preserves scheduling and suspended state. Repo batch JSON still points at
Logistics::Bee Academy::Incoterms; push.py dedupes by hash and will not re-add moved notes.
"""
import os, json, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "incoterms-deck-state.json")
DECK = "Logistics::Bee Academy::Incoterms"

def anki(a, p=None):
    q = urllib.request.Request("http://127.0.0.1:8765",
        data=json.dumps({"action": a, "version": 6, "params": p or {}}).encode(),
        headers={"Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(q, timeout=60))
    if r.get("error"):
        raise RuntimeError(str(r["error"])[:300])
    return r["result"]

def status():
    ids = anki("findCards", {"query": 'deck:"%s"' % DECK})
    print(len(ids), "cards in", DECK)

def restore():
    st = json.load(open(STATE, encoding="utf-8"))
    by = {}
    for cid, deck in st.items():
        by.setdefault(deck, []).append(int(cid))
    ids = anki("findCards", {"query": 'deck:"%s"' % DECK})
    missing = set(ids) - {int(c) for c in st}
    assert not missing, "untracked cards in deck: %s" % missing
    for deck, cs in by.items():
        anki("changeDeck", {"cards": cs, "deck": deck})
    print("restored", len(st), "cards to", len(by), "decks")

if __name__ == "__main__":
    {"status": status, "restore": restore}[__import__("sys").argv[1]]()
