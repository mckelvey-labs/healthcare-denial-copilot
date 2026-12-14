"""Grounded retrieval over a SYNTHETIC policy library.

This is the RAG pattern without the hype: retrieve first, cite the retrieved
passage, and refuse to explain beyond it. Keyword scoring is the transparent
baseline; embeddings later must beat it on retrieval evals.
"""
import re
from collections import Counter

POLICIES=[
 dict(id="POL-AUTH-01",title="Prior authorization (synthetic)",tags="authorization prior auth CO-197 reprocess",
      text="If a valid authorization was obtained before service for the same provider, procedure, and date range, request reprocessing with the authorization record rather than filing a clinical appeal."),
 dict(id="POL-NEC-01",title="Medical necessity (synthetic)",tags="medical necessity CO-50 clinical criteria appeal",
      text="Medical-necessity appeals must address the cited coverage criteria point by point with clinician documentation; assertions without records are insufficient."),
 dict(id="POL-TF-01",title="Timely filing (synthetic)",tags="timely filing CO-29 deadline proof submission",
      text="Timely-filing reconsideration requires proof of original submission, such as clearinghouse acceptance or portal confirmation, within the contractual limit."),
 dict(id="POL-PR-01",title="Patient responsibility (synthetic)",tags="deductible coinsurance copay PR-1 PR-2 PR-3 patient",
      text="Patient-responsibility amounts must be verified against benefits and allowed-amount math before collection; they are not provider appeals unless the payer applied benefits incorrectly."),
 dict(id="POL-DUP-01",title="Duplicate claims (synthetic)",tags="duplicate CO-18 original claim",
      text="For duplicate denials, work the original claim outcome first; dispute only with records proving a distinct encounter or units."),
 dict(id="POL-BUN-01",title="Bundling (synthetic)",tags="bundled CO-97 modifier distinct service",
      text="Bundling disputes require coding review and documentation that the service was distinct and separately identifiable."),
]

def _tokens(s): return Counter(re.findall(r"[a-z0-9]+",s.lower()))

def retrieve(query,top_k=2):
    q=_tokens(query); scored=[]
    for p in POLICIES:
        doc=_tokens(p["title"]+" "+p["tags"]+" "+p["text"])
        score=sum(min(q[t],doc[t]) for t in q)
        if score: scored.append((score,p))
    scored.sort(key=lambda x:-x[0])
    return [{"id":p["id"],"title":p["title"],"text":p["text"],"score":s} for s,p in scored[:top_k]]

def grounded_explanation(analysis):
    hits=retrieve(f"{analysis.category} {analysis.root_cause}")
    if not hits:
        return {"explanation":"No synthetic policy passage retrieved; human review required.","citations":[]}
    cite=hits[0]
    return {"explanation":f"{analysis.root_cause} Per {cite['id']} ({cite['title']}): {cite['text']}",
            "citations":[h["id"] for h in hits]}
