"""Copy JV Basic/JV Cloze visual styling onto the Logistics models (no field changes)."""
import json, os, urllib.request
HERE=os.path.dirname(os.path.abspath(__file__))
def anki(a,p=None):
    q=urllib.request.Request("http://127.0.0.1:8765",data=json.dumps({"action":a,"version":6,"params":p or {}}).encode(),headers={"Content-Type":"application/json"})
    return json.load(urllib.request.urlopen(q,timeout=30))
TPL={
 "Logistics Basic": {"Card 1":{
   "Front":'<div class="q">{{Front}}</div>{{#FrontImage}}<div class="fimg">{{FrontImage}}</div>{{/FrontImage}}',
   "Back":'<div class="q">{{Front}}</div>{{#FrontImage}}<div class="fimg">{{FrontImage}}</div>{{/FrontImage}}<div class="a">{{Back}}</div>{{#BackImage}}<div class="bimg">{{BackImage}}</div>{{/BackImage}}{{#Example}}<div class="ex">{{Example}}</div>{{/Example}}{{#Source}}<div class="src">{{Source}}{{#Section}} · {{Section}}{{/Section}}</div>{{/Source}}'}},
 "Logistics Cloze": {"Cloze":{
   "Front":'{{#Prompt}}<div class="ann">{{Prompt}}</div>{{/Prompt}}<div class="q">{{cloze:Text}}</div>',
   "Back":'{{#Prompt}}<div class="ann">{{Prompt}}</div>{{/Prompt}}<div class="q">{{cloze:Text}}</div>{{#Source}}<div class="src">{{Source}}{{#Section}} · {{Section}}{{/Section}}</div>{{/Source}}'}}}
def main():
    backup={}
    for name in TPL:
        backup[name]={"css":anki("modelStyling",{"modelName":name})["result"]["css"],
                      "templates":anki("modelTemplates",{"modelName":name})["result"]}
    bp=os.path.join(HERE,"out","model-style-backup.json")
    if not os.path.exists(bp):
        json.dump(backup,open(bp,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    for name,jv in [("Logistics Basic","JV Basic"),("Logistics Cloze","JV Cloze")]:
        css=anki("modelStyling",{"modelName":jv})["result"]["css"]
        r=anki("updateModelStyling",{"model":{"name":name,"css":css}})
        if r.get("error"): print("CSS ERROR",name,r["error"])
        r=anki("updateModelTemplates",{"model":{"name":name,"templates":TPL[name]}})
        if r.get("error"): print("TPL ERROR",name,r["error"])
        print(name,"styled")
if __name__=="__main__": main()
