"""Push OF1 Stack cards via AnkiConnect. Identity: bare 16-hex sha1(deck|front)."""
import json, os, re, hashlib, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
URL = "http://127.0.0.1:8765"
CONFIG_ID = 1795700345239  # Java Roadmap unlimited

def anki(action, params=None):
    req = urllib.request.Request(URL, data=json.dumps({"action": action, "version": 6, "params": params or {}}).encode(), headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=30))

def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).strip().lower()

def card_key(deck, front):
    return hashlib.sha1(f"{deck}|{front}".encode()).hexdigest()[:16]

def load_cards():
    out = []
    folder = os.path.join(HERE, "cards")
    for fn in sorted(os.listdir(folder)):
        if not fn.endswith(".json"): continue
        for b in json.load(open(os.path.join(folder, fn), encoding="utf-8")):
            out.append((fn, b["deck"], b["cards"]))
    return out

def main():
    live_ids = anki("findNotes", {"query": 'deck:"10 OF1 Stack"'})["result"]
    live = anki("notesInfo", {"notes": live_ids})["result"] if live_ids else []
    seen = {norm(n["fields"]["Front"]["value"]) for n in live}
    known_keys = {n["fields"]["CardKey"]["value"] for n in live}
    decks = set(anki("deckNames")["result"])
    batches = []
    for fn, deck, cards in load_cards():
        if deck not in decks:
            print("CREATE DECK", deck); anki("createDeck", {"deck": deck}); decks.add(deck)
        fresh = []
        for cd in cards:
            k = norm(cd["front"])
            if k in seen:
                print("DUP front:", cd["front"][:70]); continue
            seen.add(k)
            key = card_key(deck, cd["front"])
            if key in known_keys: raise SystemExit(f"KEY COLLISION {key} for {cd['front']}")
            known_keys.add(key)
            fresh.append({"deckName": deck, "modelName": "JV Basic",
                          "fields": {"Front": cd["front"], "Back": cd["back"], "Extra": cd["extra"],
                                     "Source": cd["source"], "CardKey": key, "Example": cd["example"]},
                          "tags": cd.get("tags") or ["roadmap::of1"],
                          "options": {"allowDuplicate": False}})
        if fresh: batches.append((fn, fresh))
    total = sum(len(x[1]) for x in batches)
    print("new cards prepared:", total)
    if not total: return
    ids = []
    for fn, notes in batches:
        r = anki("addNotes", {"notes": notes})
        if r.get("error"):
            errs = r["error"]
            if isinstance(errs, list) and all("duplicate" in str(e).lower() for e in errs):
                print(fn, "skipped (all duplicates)")
            else: print("ERROR in", fn, str(errs)[:500])
        got = [x for x in (r.get("result") or []) if x is not None]
        ids.extend(got)
        print(fn, "added:", len(got), "of", len(notes))
    json.dump(ids, open(os.path.join(OUT, "pushed-new.json"), "w"), indent=1)
    fixed = []
    for d in anki("deckNames")["result"]:
        if not d.startswith("10 OF1 Stack"): continue
        cid = anki("getDeckConfig", {"deck": d})["result"]["id"]
        if cid != CONFIG_ID:
            anki("setDeckConfigId", {"decks": [d], "configId": CONFIG_ID}); fixed.append(d)
    print("config synced on", len(fixed), "decks")
    print("total note ids:", len(ids))

if __name__ == "__main__": main()
