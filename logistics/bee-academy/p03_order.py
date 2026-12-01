"""Apply the 'P03 Vận hành lô xuất' study order (easy -> hard) to the live tree.

    python p03_order.py verify   # per-leaf contiguous position ranges + order match
    python p03_order.py apply    # reposition new cards 1..72, leaf by leaf
    python p03_order.py suspend  # re-suspend any card that should stay suspended

`p03-order.json` is the intended sequence per leaf. Positions go through the JSON-RPC
endpoint `POST /api/v1`, method `scheduling.repositionNewCards`: AnkiConnect v6 has no
`reposition` action, `setSpecificValueOfCard` refuses `due`, and `forgetCards` rewrites
positions to note-id order.

Repositioning rejects suspended cards ("Repositioning requires active new cards"), so
`apply` lifts suspension first and re-suspends the same ids afterwards.
"""
import os, json, sys, re, html, unicodedata, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
ORDER = os.path.join(HERE, "p03-order.json")
ROOT = "Logistics::Bee Academy::P03 Vận hành lô xuất"
LEAVES = {"00": "00 Tổng quan", "01": "01 Mô hình & Bee", "02": "02 Bộ phận & bàn giao",
          "03": "03 Lô xuất FCL 8 bước", "04": "04 Phối hợp & sự cố",
          "05": "05 Lấy rỗng nội địa đầu xuất"}
URL = "http://127.0.0.1:8765"


def ac(a, p=None):
    q = urllib.request.Request(URL, data=json.dumps({"action": a, "version": 6, "params": p or {}}).encode(),
        headers={"Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(q, timeout=120))
    if r.get("error"):
        raise RuntimeError(str(r["error"])[:300])
    return r["result"]


def rpc(method, **params):
    q = urllib.request.Request(URL + "/api/v1",
        data=json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode(),
        headers={"Content-Type": "application/json"})
    try:
        return json.loads(urllib.request.urlopen(q, timeout=90).read().decode())
    except urllib.error.HTTPError as e:
        return {"HTTP": e.code, "body": e.read().decode()[:300]}


def key(s):
    s = unicodedata.normalize("NFC", re.sub(r"<[^>]+>", "", html.unescape(s)))
    return re.sub(r"\s+", " ", s).strip().lower()


def leaf_cards(leaf):
    deck = ROOT + "::" + LEAVES[leaf]
    return ac("cardsInfo", {"cards": ac("findCards", {"query": 'deck:"%s" -deck:"%s::*"' % (deck, deck)})})


def suspended_ids():
    return [c["cardId"] for c in ac("cardsInfo", {"cards": ac("findCards", {"query": 'deck:"%s"' % ROOT})})
            if c["queue"] == -1]


def apply():
    order = json.load(open(ORDER, encoding="utf-8"))
    susp = suspended_ids()
    if susp:
        ac("unsuspend", {"cards": susp})
    pos = 1
    for leaf, fronts in order.items():
        byk = {key(c["fields"]["Front"]["value"]): c for c in leaf_cards(leaf)}
        missing = [f for f in fronts if key(f) not in byk]
        assert not missing, "not in deck %s: %s" % (leaf, missing)
        assert len(fronts) == len(byk), "order lists %d, deck has %d (%s)" % (len(fronts), len(byk), leaf)
        seq = [str(byk[key(f)]["cardId"]) for f in fronts]
        res = rpc("scheduling.repositionNewCards", cardIds=seq, startingFrom=pos,
                  stepSize=1, randomize=False, shiftExisting=False)
        print("%-26s %2d at %d..%d  %s" % (LEAVES[leaf], len(seq), pos, pos + len(seq) - 1,
                                           res.get("result") or res.get("error", {}).get("message")))
        pos += len(seq)
    if susp:
        ac("suspend", {"cards": susp})
        print("re-suspended", len(susp), "cards")
    print("total positioned:", pos - 1)


def verify():
    order = json.load(open(ORDER, encoding="utf-8"))
    ok = True
    for leaf, fronts in order.items():
        infos = sorted(leaf_cards(leaf), key=lambda c: c["due"])
        got = [key(c["fields"]["Front"]["value"]) for c in infos]
        want = [key(f) for f in fronts]
        dues = [c["due"] for c in infos]
        contig = dues == list(range(dues[0], dues[0] + len(dues)))
        good = got == want and contig
        ok &= good
        print("%-26s n=%2d %s due=%d..%d" % (LEAVES[leaf], len(infos), "OK " if good else "BAD", dues[0], dues[-1]))
        if not good:
            for g, w in zip(got, want):
                if g != w:
                    print("   got:", g[:60], "| want:", w[:60])
    print("ALL OK" if ok else "ORDER BROKEN")
    print("root-level cards:", len(ac("findCards", {"query": 'deck:"%s" -deck:"%s::*"' % (ROOT, ROOT)})))


def suspend():
    """Re-suspend the cards recorded as suspended when the order was first applied."""
    p = os.path.join(HERE, "p03-suspended.json")
    ids = json.load(open(p)) if os.path.exists(p) else []
    ac("suspend", {"cards": ids})
    print("suspended", len(ids))


if __name__ == "__main__":
    {"apply": apply, "verify": verify, "suspend": suspend}[sys.argv[1]]()
