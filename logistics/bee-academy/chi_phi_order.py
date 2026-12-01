"""Apply the 'Chi phí theo chặng' study order (easy -> hard) to the live tree.

    python chi_phi_order.py apply    # reposition new cards 1..46, leaf by leaf
    python chi_phi_order.py verify   # per-leaf contiguous position ranges
    python chi_phi_order.py restore  # undo: back to a single pile inside each leaf

`chi-phi-order.json` is the intended sequence per leaf. AnkiConnect v6 exposes no
`reposition` action; new-card positions are set through the JSON-RPC endpoint
`POST /api/v1` with method `scheduling.repositionNewCards`. `setSpecificValueOfCard`
refuses `due` (protected state) and `forgetCards` resets positions to note-id order,
so neither can order a deck.
"""
import os, json, sys, re, html, unicodedata, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
ORDER = os.path.join(HERE, "chi-phi-order.json")
ROOT = "Logistics::Bee Academy::Chi phí theo chặng"
URL = "http://127.0.0.1:8765"


def ac(a, p=None):
    q = urllib.request.Request(URL, data=json.dumps({"action": a, "version": 6, "params": p or {}}).encode(),
        headers={"Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(q, timeout=90))
    if r.get("error"):
        raise RuntimeError(str(r["error"])[:300])
    return r["result"]


def rpc(method, **params):
    q = urllib.request.Request(URL + "/api/v1",
        data=json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode(),
        headers={"Content-Type": "application/json"})
    try:
        return json.loads(urllib.request.urlopen(q, timeout=60).read().decode())
    except urllib.error.HTTPError as e:
        return {"HTTP": e.code, "body": e.read().decode()[:300]}


def key(s):
    s = unicodedata.normalize("NFC", re.sub(r"<[^>]+>", "", html.unescape(s)))
    return re.sub(r"\s+", " ", s).strip().lower()


def leaf_cards(leaf):
    deck = ROOT + "::" + leaf
    return ac("cardsInfo", {"cards": ac("findCards", {"query": 'deck:"%s" -deck:"%s::*"' % (deck, deck)})})


def apply():
    order = json.load(open(ORDER, encoding="utf-8"))
    pos = 1
    for leaf, fronts in order.items():
        byk = {key(c["fields"]["Front"]["value"]): c for c in leaf_cards(leaf)}
        missing = [f for f in fronts if key(f) not in byk]
        assert not missing, "not in deck %s: %s" % (leaf, missing)
        assert len(fronts) == len(byk), "order lists %d fronts, deck has %d (%s)" % (len(fronts), len(byk), leaf)
        seq = [str(byk[key(f)]["cardId"]) for f in fronts
               if byk[key(f)]["type"] == 0 and byk[key(f)]["queue"] == 0]
        res = rpc("scheduling.repositionNewCards", cardIds=seq, startingFrom=pos,
                  stepSize=1, randomize=False, shiftExisting=False)
        print("%-28s %2d cards at %d..%d  %s" % (leaf, len(seq), pos, pos + len(seq) - 1,
                                                 res.get("result") or res))
        pos += len(seq)
    print("total positioned:", pos - 1)


def verify():
    """Positions are small integers; legacy cards keep their old due, so ignore those.

    A leaf can hold three kinds of card: new cards this tree positioned (due = 1..N),
    legacy cards that were merged in and are still new but never repositioned (due in the
    1.6e9 range), and reviewed cards (type != 0). Only the first kind is asserted.
    """
    order = json.load(open(ORDER, encoding="utf-8"))
    ok = True
    for leaf, fronts in order.items():
        infos = [c for c in leaf_cards(leaf) if c["due"] <= 400]
        infos.sort(key=lambda c: c["due"])
        got = [key(c["fields"]["Front"]["value"]) for c in infos]
        want = [key(f) for f in fronts if key(f) in set(got)]
        dues = [c["due"] for c in infos]
        contig = not dues or dues == list(range(dues[0], dues[0] + len(dues)))
        good = got == want and contig
        ok &= good
        print("%-28s positioned=%2d %s due=%s" % (leaf, len(infos), "OK " if good else "BAD",
                                                  ("%d..%d" % (dues[0], dues[-1])) if dues else "-"))
        if not good:
            for g, w in zip(got, want):
                if g != w:
                    print("   got:", g[:60], "| want:", w[:60])
    print("ALL OK" if ok else "ORDER BROKEN")
    print("root-level cards:", len(ac("findCards", {"query": 'deck:"%s" -deck:"%s::*"' % (ROOT, ROOT)})))


def restore():
    """Collapse each leaf back to the order the notes were created in (note id)."""
    for leaf in json.load(open(ORDER, encoding="utf-8")):
        seq = [str(c["cardId"]) for c in sorted(leaf_cards(leaf), key=lambda c: c["cardId"])]
        pos = 1
        for leaf2, other in json.load(open(ORDER, encoding="utf-8")).items():
            if leaf2 == leaf:
                break
            pos += len(other)
        rpc("scheduling.repositionNewCards", cardIds=seq, startingFrom=pos,
            stepSize=1, randomize=False, shiftExisting=False)
        print("reset", leaf, len(seq))


if __name__ == "__main__":
    {"apply": apply, "verify": verify, "restore": restore}[sys.argv[1]]()
