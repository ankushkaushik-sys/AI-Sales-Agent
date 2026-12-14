from src.knowledge_base import retrieve
CASES=[
 ("basic one event type one calendar","Free"),
 ("sales team round robin lead routing","Teams"),
 ("meeting recap AI assistance","Standard Plus"),
 ("enterprise SSO compliance audit logs","Enterprise"),
 ("discount request","discount")
]
def run_tests():
    out=[]
    for query,expected in CASES:
        hits=retrieve(query,3); text=" ".join(x["title"]+" "+x["text"] for x in hits).lower()
        out.append({"query":query,"expected":expected,"passed":expected.lower() in text,
                    "retrieved":[x["title"] for x in hits]})
    return out
