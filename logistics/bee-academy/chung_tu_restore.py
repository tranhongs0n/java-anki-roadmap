"""Undo the Chứng từ deck split: return all 33 cards to P02.

    python chung_tu_restore.py status
    python chung_tu_restore.py restore
"""
import os, json, sys, urllib.request
HERE=os.path.dirname(os.path.abspath(__file__))
STATE=os.path.join(HERE,"chung-tu-deck-state.json")
PARENT="Logistics::Bee Academy::P02 Incoterms & chứng từ"

def anki(a,p=None):
    q=urllib.request.Request("http://127.0.0.1:8765",data=json.dumps({"action":a,"version":6,"params":p or {}}).encode(),headers={"Content-Type":"application/json"})
    r=json.load(urllib.request.urlopen(q,timeout=60))
    if r.get("error"): raise RuntimeError(str(r["error"])[:200])
    return r["result"]

def status():
    st=json.load(open(STATE,encoding="utf-8"))
    cs=[int(c) for c in st]
    from collections import Counter
    print(Counter(c["deckName"] for c in anki("cardsInfo",{"cards":cs}) if c))

def restore():
    st=json.load(open(STATE,encoding="utf-8"))
    anki("changeDeck",{"cards":[int(c) for c in st],"deck":PARENT})
    print("returned",len(st),"cards to",PARENT)

if __name__=="__main__":
    {"status":status,"restore":restore}[sys.argv[1]]()
