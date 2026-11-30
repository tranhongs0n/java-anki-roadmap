"""Order Incoterms study from overview to advanced via numbered subdecks.

    python incoterms_study_order.py status
    python incoterms_study_order.py restore

The parent deck uses preset 'Incoterms Sequential': gather by deck (alphabetical
subdecks, ascending position) and no shuffle. changeDeck preserved every card's
reviews and suspension state.
"""
import os, json, sys, urllib.request
HERE=os.path.dirname(os.path.abspath(__file__))
STATE=os.path.join(HERE,"incoterms-order-state.json")
PARENT="Logistics::Bee Academy::Incoterms"

def anki(a,p=None):
    q=urllib.request.Request("http://127.0.0.1:8765",data=json.dumps({"action":a,"version":6,"params":p or {}}).encode(),headers={"Content-Type":"application/json"})
    r=json.load(urllib.request.urlopen(q,timeout=60))
    if r.get("error"): raise RuntimeError(str(r["error"])[:200])
    return r["result"]

def status():
    for d in sorted(anki("deckNames")):
        if d.startswith(PARENT):
            print(len(anki("findCards",{"query":f'deck:"{d}" -deck:"{d}::*"'})),d)

def restore():
    st=json.load(open(STATE,encoding="utf-8"))
    for deck in sorted({v["deck"] for v in st.values()}):
        pass
    ids=[int(c) for c in st]
    anki("changeDeck",{"cards":ids,"deck":PARENT})
    print("returned",len(ids),"cards to",PARENT)

if __name__=="__main__":
    {"status":status,"restore":restore}[sys.argv[1]]()
