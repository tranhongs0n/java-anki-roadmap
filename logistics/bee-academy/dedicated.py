"""Move Bee Academy cards into their own deck tree under the Logistics root.

    python dedicated.py move     # snapshot original decks, create targets, move 92 cards
    python dedicated.py restore  # put every card back in its original deck
    python dedicated.py status

changeDeck preserves scheduling and suspended state. Tags stay unchanged, so focus.py
still controls which module is awake.
"""
import os, sys, json, urllib.request
HERE=os.path.dirname(os.path.abspath(__file__))
STATE=os.path.join(HERE,"out","deck-state.json")
ROOT="Logistics::Bee Academy"
TARGETS={"module::P01":ROOT+"::P01 Nền tảng",
         "module::P02":ROOT+"::P02 Incoterms & chứng từ",
         "module::P03":ROOT+"::P03 Vận hành công ty",
         "module::QT01-02":ROOT+"::QT FCL",
         "module::QT03-04":ROOT+"::QT LCL",
         "module::QT05-06":ROOT+"::QT Air",
         "module::QT07-08":ROOT+"::QT Đường bộ"}
def anki(a,p=None):
    q=urllib.request.Request("http://127.0.0.1:8765",data=json.dumps({"action":a,"version":6,"params":p or {}}).encode(),headers={"Content-Type":"application/json"})
    return json.load(urllib.request.urlopen(q,timeout=60))
def move():
    if os.path.exists(STATE): raise SystemExit("state exists: already moved (use restore first)")
    cards=anki("findCards",{"query":'tag:"book::bee-academy"'})["result"]
    info=anki("cardsInfo",{"cards":cards})["result"]
    json.dump({str(c["cardId"]):c["deckName"] for c in info},open(STATE,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    cfg=anki("getDeckConfig",{"deck":"Logistics::VNM 00 Tổng quan"})["result"]["id"]
    decks=set(anki("deckNames")["result"])
    for d in [ROOT]+list(TARGETS.values()):
        if d not in decks:
            anki("createDeck",{"deck":d}); decks.add(d)
        anki("setDeckConfigId",{"decks":[d],"configId":cfg})
    for tag,target in TARGETS.items():
        ids=anki("findCards",{"query":'tag:"%s"'%tag})["result"]
        if ids: anki("changeDeck",{"cards":ids,"deck":target})
        print(tag,"->",target,":",len(ids))
    print("moved",len(cards),"cards")
def restore():
    st=json.load(open(STATE,encoding="utf-8"))
    by=collections.defaultdict(list)
    for cid,deck in st.items(): by[deck].append(int(cid))
    for deck,ids in by.items(): anki("changeDeck",{"cards":ids,"deck":deck})
    os.remove(STATE); print("restored",len(st),"cards to",len(by),"decks")
def status():
    cards=anki("findCards",{"query":'tag:"book::bee-academy"'})["result"]
    info=anki("cardsInfo",{"cards":cards})["result"]
    for deck,n in sorted(collections.Counter(c["deckName"] for c in info).items()): print("  ",n,deck)
    print("  awake:",len(anki("findCards",{"query":'tag:"book::bee-academy" -is:suspended'})["result"]))
if __name__=="__main__":
    {"move":move,"restore":restore,"status":status}[sys.argv[1]]()
