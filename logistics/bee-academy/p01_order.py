"""Apply the 'P01 Nền tảng lô hàng' study order (easy -> hard) to the live tree.

    python p01_order.py verify   # per-leaf sequence of new cards (+ contiguous positions)
    python p01_order.py apply    # reposition the new cards 1..44, leaf by leaf
    python p01_order.py suspend  # re-suspend the cards recorded as suspended

Only cards still in the new state can be repositioned; the 66 legacy cards that were
merged in already carry review history and keep their due, so they sit wherever their
old schedule puts them. The new cards were positioned to fill the ladder in front of
them, which is why `verify` asserts the new-card sequence rather than a full leaf order.

`p01-order.json` is the intended sequence per leaf. Positions go through the JSON-RPC
endpoint `POST /api/v1`, method `scheduling.repositionNewCards`: AnkiConnect v6 has no
`reposition` action, `setSpecificValueOfCard` refuses `due`, and `forgetCards` rewrites
positions to note-id order.

Repositioning rejects suspended cards ("Repositioning requires active new cards"), so
`apply` lifts suspension first and re-suspends the same ids afterwards.
"""
import os, json, sys, re, html, unicodedata, urllib.request, urllib.error
from collections import defaultdict, deque

HERE = os.path.dirname(os.path.abspath(__file__))
ORDER = os.path.join(HERE, "p01-order.json")
ROOT = "Logistics::Bee Academy::P01 Nền tảng lô hàng"
LEAVES = {"00": "00 Tổng quan", "01": "01 Bốn dòng chảy & các bên", "02": "02 Năm phương thức vận tải",
          "03": "03 Container & thiết bị", "04": "04 Loại xe vận chuyển",
          "05": "05 Hạ tầng logistics", "06": "06 Case & vai trò",}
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


def queues(cards):
    """Key cards by normalised Front, keeping every card: six image cards share one Front."""
    q = defaultdict(deque)
    for c in cards:
        q[key(c["fields"]["Front"]["value"])].append(c)
    return q


def suspended_ids():
    return [c["cardId"] for c in ac("cardsInfo", {"cards": ac("findCards", {"query": 'deck:"%s"' % ROOT})})
            if c["queue"] == -1]


def apply():
    """Only cards still in new state can be repositioned; reviewed cards keep their due."""
    order = json.load(open(ORDER, encoding="utf-8"))
    susp = suspended_ids()
    if susp:
        ac("unsuspend", {"cards": susp})
    pos = 1
    for leaf, fronts in order.items():
        q = queues(leaf_cards(leaf))
        missing = [f for f in fronts if not q[key(f)]]
        assert not missing, "not in deck %s: %s" % (leaf, missing)
        picked = [q[key(f)].popleft() for f in fronts]
        assert not any(q.values()), "unlisted cards in %s: %s" % (leaf, [c["fields"]["Front"]["value"] for d in q.values() for c in d])
        print("%-26s %2d new of %d" % (leaf, sum(1 for c in picked if c["type"] == 0), len(fronts)))
        seq = [str(c["cardId"]) for c in picked if c["type"] == 0 and c["queue"] == 0]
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
    """Reviewed cards keep their old due, so only new cards are asserted in sequence."""
    order = json.load(open(ORDER, encoding="utf-8"))
    ok = True
    for leaf, fronts in order.items():
        infos = [c for c in sorted(leaf_cards(leaf), key=lambda c: c["due"]) if c["type"] == 0]
        got = [key(c["fields"]["Front"]["value"]) for c in infos]
        want = [key(f) for f in fronts if key(f) in set(got)]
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
    p = os.path.join(HERE, "p01-suspended.json")
    ids = json.load(open(p)) if os.path.exists(p) else []
    ac("suspend", {"cards": ids})
    print("suspended", len(ids))


if __name__ == "__main__":
    {"apply": apply, "verify": verify, "suspend": suspend}[sys.argv[1]]()
