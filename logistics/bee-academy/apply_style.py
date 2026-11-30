"""Apply Java visual styling plus Logistics-specific fields/templates/image limits."""
import json, os, urllib.request
HERE=os.path.dirname(os.path.abspath(__file__))
def anki(a,p=None):
    q=urllib.request.Request("http://127.0.0.1:8765",data=json.dumps({"action":a,"version":6,"params":p or {}}).encode(),headers={"Content-Type":"application/json"})
    return json.load(urllib.request.urlopen(q,timeout=30))
FIELDS={
 "Logistics Basic":["Example","FrontImage","BackImage","Extra"],
 "Logistics Cloze":["Extra","Example"],
}
TPL={
 "Logistics Basic": {"Card 1":{
   "Front":'<div class="q">{{Front}}</div>{{#FrontImage}}<div class="fimg">{{FrontImage}}</div>{{/FrontImage}}',
   "Back":'<div class="q">{{Front}}</div>{{#FrontImage}}<div class="fimg">{{FrontImage}}</div>{{/FrontImage}}<div class="a">{{Back}}</div>{{#BackImage}}<div class="bimg">{{BackImage}}</div>{{/BackImage}}{{#Extra}}<div class="extra">{{Extra}}</div>{{/Extra}}{{#Example}}<div class="ex">{{Example}}</div>{{/Example}}{{#Source}}<div class="src">{{Source}}{{#Section}} · {{Section}}{{/Section}}</div>{{/Source}}'}},
 "Logistics Cloze": {"Cloze":{
   "Front":'{{#Prompt}}<div class="ann">{{Prompt}}</div>{{/Prompt}}<div class="q">{{cloze:Text}}</div>',
   "Back":'{{#Prompt}}<div class="ann">{{Prompt}}</div>{{/Prompt}}<div class="q">{{cloze:Text}}</div>{{#Extra}}<div class="extra">{{Extra}}</div>{{/Extra}}{{#Example}}<div class="ex">{{Example}}</div>{{/Example}}{{#Source}}<div class="src">{{Source}}{{#Section}} · {{Section}}{{/Section}}</div>{{/Source}}'}}}
BOUND='''
/* ---------- bounded images (width + height limits, like Concrete Words) ---------- */
.card img {
  display:block; width:auto; height:auto; max-width:min(420px, 100%);
  max-height:150px; object-fit:contain; margin:.8em auto .4em;
}
@media screen and (max-width:767px) { .card img { max-width:100%; max-height:320px; } }
:is(.mobile, .iphone, .android):not(.ipad) .card img { max-width:100%; max-height:320px; }
'''
def main():
    backup={}
    for name in TPL:
        backup[name]={"css":anki("modelStyling",{"modelName":name})["result"]["css"],
                      "templates":anki("modelTemplates",{"modelName":name})}
    bp=os.path.join(HERE,"out","model-style-backup.json")
    if not os.path.exists(bp):
        json.dump(backup,open(bp,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    for name,jv in [("Logistics Basic","JV Basic"),("Logistics Cloze","JV Cloze")]:
        for field in FIELDS[name]:
            if field not in anki("modelFieldNames",{"modelName":name})["result"]:
                anki("modelFieldAdd",{"modelName":name,"fieldName":field})
        css=anki("modelStyling",{"modelName":jv})["result"]["css"]
        if "bounded images" not in css: css+=BOUND
        r=anki("updateModelStyling",{"model":{"name":name,"css":css}})
        if r.get("error"): print("CSS ERROR",name,r["error"])
        r=anki("updateModelTemplates",{"model":{"name":name,"templates":TPL[name]}})
        if r.get("error"): print("TPL ERROR",name,r["error"])
        print(name,"styled")
if __name__=="__main__": main()
