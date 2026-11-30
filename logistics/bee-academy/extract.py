import os, sys, json, pymupdf, re
src, out = sys.argv[1], sys.argv[2]
index=[]
for name in sorted(os.listdir(src)):
    if not name.lower().endswith(".pdf"): continue
    d=pymupdf.open(os.path.join(src,name))
    stem=name[:-4]
    chunks=[]
    for i,pg in enumerate(d,1):
        chunks.append("=== p%d ===" % i)
        chunks.append(pg.get_text("text").strip())
    txt="\n".join(chunks)
    open(os.path.join(out,"raw",stem+".txt"),"w",encoding="utf-8").write(txt)
    index.append({"file":name,"stem":stem,"pages":len(d),"chars":len(txt),"toc":d.get_toc()})
json.dump(index,open(os.path.join(out,"index.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
for x in index: print(x["stem"],"pages",x["pages"],"chars",x["chars"],"toc",len(x["toc"]))
