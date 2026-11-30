"""Study Bee Academy first: suspend textbook cards, unlock one Bee module at a time.

    python focus.py start [P01|P02|P03|QT]   # snapshot + open one module (default P01)
    python focus.py next                     # P01 -> P02 -> P03 -> QT -> all
    python focus.py all                      # unlock all 92 Bee cards
    python focus.py status
    python focus.py restore                  # put every card back exactly as before

All state is card-id based: this AnkiConnect build needs card ids for suspend/unsuspend,
and findCards handles the deck/tag queries without a slow notesInfo pass.
"""
import os, sys, json, urllib.request
HERE=os.path.dirname(os.path.abspath(__file__))
STATE=os.path.join(HERE,"out","focus-state.json")
ORDER=["P01","P02","P03","QT","all"]
Q={"P01":'tag:"module::P01"',"P02":'tag:"module::P02"',"P03":'tag:"module::P03"',
   "QT":'tag:"module::QT01-02" tag:"module::QT03-04"'}
def anki(a,p=None):
    q=urllib.request.Request("http://127.0.0.1:8765",data=json.dumps({"action":a,"version":6,"params":p or {}}).encode(),headers={"Content-Type":"application/json"})
    return json.load(urllib.request.urlopen(q,timeout=60))
def cards(q): return set(anki("findCards",{"query":q})["result"])
def set_cards(action, ids):
    ids=sorted(ids)
    for i in range(0,len(ids),500): anki(action,{"cards":ids[i:i+500]})
def snapshot():
    if os.path.exists(STATE): return json.load(open(STATE,encoding="utf-8"))
    st={"original_suspended":sorted(cards('deck:"Logistics" is:suspended')),"active":None}
    json.dump(st,open(STATE,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    return st
def groups():
    allc=cards('deck:"Logistics"'); bee=cards('tag:"book::bee-academy"')
    mods={m:cards(q) for m,q in Q.items()}
    mods["QT"]=cards('tag:"module::QT01-02"')|cards('tag:"module::QT03-04"')|cards('tag:"module::QT05-06"')|cards('tag:"module::QT07-08"')
    return allc,bee,mods
def apply(st,active):
    allc,bee,mods=groups(); orig=set(st["original_suspended"])
    keep=bee if active=="all" else mods[active]
    set_cards("suspend",(allc-keep)-orig)
    set_cards("unsuspend",keep-orig)
    st["active"]=active
    json.dump(st,open(STATE,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    print("active:",active,"| awake cards:",len(keep-orig),"| suspended cards:",len((allc-keep)-orig))
def status(st):
    awake=cards('deck:"Logistics" -is:suspended'); _,bee,mods=groups()
    for m in ORDER[:-1]: print("  %-4s %3d / %3d cards awake"%(m,len(mods[m]&awake),len(mods[m])))
    print("  active module:",st["active"],"| non-Bee awake cards:",len(awake-bee))
def main():
    cmd=sys.argv[1] if len(sys.argv)>1 else "start"
    st=snapshot()
    if cmd=="start": apply(st,sys.argv[2] if len(sys.argv)>2 else "P01")
    elif cmd=="next":
        i=ORDER.index(st["active"]) if st["active"] in ORDER else -1
        apply(st,ORDER[min(i+1,len(ORDER)-1)])
    elif cmd=="all": apply(st,"all")
    elif cmd=="status": status(st)
    elif cmd=="restore":
        allc=cards('deck:"Logistics"'); orig=set(st["original_suspended"])
        set_cards("unsuspend",allc-orig); set_cards("suspend",orig)
        os.remove(STATE); print("restored",len(allc),"cards")
    else: raise SystemExit("unknown command: "+cmd)
if __name__=="__main__": main()
