import time
from openai import OpenAI
from src.config import OPENAI_API_KEY,OPENAI_MODEL
from src.knowledge_base import retrieve
from src.database import connect
SYSTEM='''You are a concise, professional Calendly sales assistant. Discover needs, ask relevant questions,
recommend only when requirements support it, and use the supplied knowledge. Never invent features,
prices, discounts, limits, competitor claims or availability. Prices are not in the local catalogue:
refer to https://calendly.com/pricing/ and never guess. Never claim to book, email, create an account
or complete an action unless a connected system confirms it. Respect opt-outs. Escalate uncertain
contractual, billing, security or account-specific questions to a human.'''
def answer(lid,query,history):
    if not OPENAI_API_KEY: raise RuntimeError("OPENAI_API_KEY is not configured.")
    start=time.perf_counter(); hits=retrieve(query,5)
    context="\n".join(f"{x['title']}: {x['text']}" for x in hits)
    msgs=[{"role":m["role"],"content":m["content"]} for m in history[-12:] if m["role"] in ("user","assistant")]
    msgs.append({"role":"user","content":f"Customer: {query}\nVerified knowledge:\n{context}\nAnswer only with supported claims."})
    res=OpenAI(api_key=OPENAI_API_KEY).responses.create(model=OPENAI_MODEL,instructions=SYSTEM,input=msgs)
    latency=(time.perf_counter()-start)*1000; usage=getattr(res,"usage",None)
    inp=getattr(usage,"input_tokens",0) if usage else 0; out=getattr(usage,"output_tokens",0) if usage else 0
    # Directional placeholder rates only; update from current provider pricing before reporting economics.
    cost=inp*0.00000015+out*0.00000060
    with connect() as c:
        c.execute("INSERT INTO model_runs(model,latency_ms,input_tokens,output_tokens,cost_usd,success) VALUES(?,?,?,?,?,1)",(OPENAI_MODEL,latency,inp,out,cost))
        c.execute("INSERT INTO events(lead_id,event_type,detail,value) VALUES(?,?,?,?)",(lid,"ai_interaction",f"{latency:.0f}ms",cost))
    return res.output_text.strip(),{"latency_ms":latency,"cost_usd":cost,"retrieval":hits}
