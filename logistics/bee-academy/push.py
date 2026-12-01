"""Push Bee Academy cards into the existing Logistics tree via AnkiConnect."""
import os, re, json, hashlib, urllib.request
HERE=os.path.dirname(os.path.abspath(__file__))
URL="http://127.0.0.1:8765"
def anki(a,p=None):
    q=urllib.request.Request(URL,data=json.dumps({"action":a,"version":6,"params":p or {}}).encode(),headers={"Content-Type":"application/json"})
    return json.load(urllib.request.urlopen(q,timeout=30))
FIELD_KEYS={"example":"Example","extra":"Extra","front_image":"FrontImage","back_image":"BackImage"}
def norm(s): return re.sub(r"\s+"," ",re.sub("<[^>]+>","",s)).strip().lower()
def main():
    cfg=anki("getDeckConfig",{"deck":"Logistics::VNM 00 Tổng quan"})["result"]["id"]
    live_ids=anki("findNotes",{"query":'deck:"Logistics"'})["result"]
    live=anki("notesInfo",{"notes":live_ids})["result"] if live_ids else []
    seen={n["fields"]["LogisticsHash"]["value"] for n in live if "LogisticsHash" in n["fields"]}
    decks=set(anki("deckNames")["result"])
    totals={"new":0,"skipped":0}
    ids=[]
    for fn in sorted(os.listdir(os.path.join(HERE,"cards"))):
        if not fn.endswith(".json"): continue
        b=json.load(open(os.path.join(HERE,"cards",fn),encoding="utf-8"))
        deck=b["deck"]
        if deck not in decks:
            anki("createDeck",{"deck":deck}); decks.add(deck)
            anki("setDeckConfigId",{"decks":[deck],"configId":cfg})
        notes=[]
        for cd in b["cards"]:
            h=cd.get("hash") or hashlib.md5(cd["front"].strip().encode()).hexdigest()
            if h in seen:
                totals["skipped"]+=1; continue
            seen.add(h)
            notes.append({"deckName":deck,"modelName":"Logistics Basic",
                "fields":{"Front":cd["front"],"Back":cd["back"],"Source":cd["source"],
                          "LogisticsHash":h,"Section":cd["section"],
                          **{FIELD_KEYS[k]:cd[k] for k in FIELD_KEYS if k in cd}},
                "tags":b.get("tags",[]),
                "options":{"allowDuplicate":False,"duplicateScope":"deck"}})
        if not notes: continue
        r=anki("addNotes",{"notes":notes})
        err=r.get("error")
        if err:
            if isinstance(err,list) and all("duplicate" in str(e).lower() for e in err): pass
            else: print("ERROR",fn,str(err)[:300])
        got=[x for x in (r.get("result") or []) if x is not None]
        ids.extend(got); totals["new"]+=len(got)
        print(fn,"added",len(got),"of",len(notes))
    json.dump(ids,open(os.path.join(HERE,"out","pushed-new.json"),"w"),indent=1)
    fixed=0
    for d in anki("deckNames")["result"]:
        if not d.startswith("Logistics"): continue
        if d.startswith(("Logistics::Incoterms", "Logistics::Chứng từ", "Logistics::Bee Academy::Incoterms", "Logistics::Bee Academy::Chứng từ", "Logistics::Bee Academy::Chi phí theo chặng", "Logistics::Bee Academy::P03 Vận hành lô xuất", "Logistics::Bee Academy::P01 Nền tảng lô hàng", "Logistics::Bee Academy::QT FCL", "Logistics::Bee Academy::QT LCL", "Logistics::Bee Academy::QT Air", "Logistics::Bee Academy::QT Đường bộ")): continue  # sequential study presets
        if anki("getDeckConfig",{"deck":d})["result"]["id"]!=cfg:
            anki("setDeckConfigId",{"decks":[d],"configId":cfg}); fixed+=1
    print("config fixed:",fixed,"| totals:",totals)
if __name__=="__main__": main()
