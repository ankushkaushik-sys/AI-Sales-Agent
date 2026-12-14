import json,re
import numpy as np
from src.config import ROOT,OPENAI_API_KEY,EMBEDDING_MODEL
from src.database import connect
def docs():
    out=[]
    for fn,key,prefix in [("products.json","plans","plan"),("faqs.json","faqs","faq"),("objections.json","rules","objection")]:
        data=json.loads((ROOT/"data"/fn).read_text(encoding="utf-8"))
        for i,x in enumerate(data[key]):
            if prefix=="plan":
                title=x["name"]; body=f"{title}. {x['target']}. {x['summary']}. {' '.join(x['features'])}. {' '.join(x['signals'])}"; did=x["id"]
            elif prefix=="faq":
                title=x["question"]; body=title+" "+x["answer"]+" "+" ".join(x.get("tags",[])); did=x["id"]
            else:
                title=x["objection"]; body=title+" "+x["guidance"]; did=x["id"]
            out.append({"id":prefix+":"+did,"title":title,"text":body})
    return out
def _embed(texts):
    from openai import OpenAI
    res=OpenAI(api_key=OPENAI_API_KEY).embeddings.create(model=EMBEDDING_MODEL,input=texts)
    return [v.embedding for v in res.data]
def retrieve(query,top_k=5):
    corpus=docs()
    if OPENAI_API_KEY:
        try:
            with connect() as c: cache={r["doc_id"]:json.loads(r["vector"]) for r in c.execute("SELECT doc_id,vector FROM embeddings")}
            missing=[d for d in corpus if d["id"] not in cache]
            if missing:
                vecs=_embed([d["text"] for d in missing])
                with connect() as c:
                    for d,v in zip(missing,vecs):
                        c.execute("INSERT OR REPLACE INTO embeddings VALUES(?,?,?)",(d["id"],d["text"],json.dumps(v)))
                        cache[d["id"]]=v
            q=np.array(_embed([query])[0],dtype=float); ranked=[]
            for d in corpus:
                v=np.array(cache[d["id"]],dtype=float)
                score=float(q@v/(np.linalg.norm(q)*np.linalg.norm(v)+1e-12))
                ranked.append({**d,"score":score,"method":"embedding"})
            return sorted(ranked,key=lambda x:x["score"],reverse=True)[:top_k]
        except Exception:
            pass
    tok=lambda s:set(re.findall(r"[a-z0-9]+",s.lower()))
    q=tok(query); ranked=[]
    for d in corpus:
        t=tok(d["text"]); score=len(q&t)/(len(q|t) or 1)
        ranked.append({**d,"score":score,"method":"keyword-fallback"})
    return sorted(ranked,key=lambda x:x["score"],reverse=True)[:top_k]
