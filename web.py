#!/usr/bin/env python3
"""Zero-dependency web demo: python web.py  -> http://localhost:8000
Stdlib http.server keeps the demo runnable anywhere; FastAPI is the v1.0 step.
"""
import html, json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from denial_copilot.engine import analyze_case
from denial_copilot.eval import load_cases
from denial_copilot.models import ClaimCase
from denial_copilot.policy import grounded_explanation

DATA=Path(__file__).parent/"data"/"synthetic_cases.json"

def rows():
    out=[]
    for r in load_cases(DATA):
        r=dict(r); r.pop("expected_category",None)
        case=ClaimCase.from_dict(r); a=analyze_case(case); g=grounded_explanation(a)
        out.append((case,a,g))
    return out

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path=="/api/cases":
            body=json.dumps([a.to_dict() for _,a,_ in rows()]).encode()
            self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(body); return
        cards=""
        for case,a,g in rows():
            cards+=f"""<article><h2>{html.escape(a.case_id)} - {html.escape(a.category)}</h2>
            <p><b>{html.escape(case.carc)}</b> | ${a.amount_at_risk} | appealability: {html.escape(a.appealability)} |
            review: {"REQUIRED" if a.human_review_required else "spot-check"}</p>
            <p>{html.escape(a.plain_english)}</p><p><i>{html.escape(g["explanation"])}</i></p>
            <ul>{''.join(f"<li>{html.escape(x)}</li>" for x in a.next_actions)}</ul></article>"""
        page=f"""<!doctype html><title>Healthcare Denial Copilot</title>
        <style>body{{font-family:system-ui;max-width:900px;margin:2rem auto;padding:0 1rem}}article{{border:1px solid #ccc;border-radius:12px;padding:1rem;margin:1rem 0}}</style>
        <h1>Healthcare Denial Copilot</h1><p>Synthetic data only. Deterministic rules first, grounded explanations second, human review always.</p>{cards}"""
        body=page.encode(); self.send_response(200); self.send_header("Content-Type","text/html"); self.end_headers(); self.wfile.write(body)
    def log_message(self,*args): pass

if __name__=="__main__":
    print("http://localhost:8000"); HTTPServer(("127.0.0.1",8000),H).serve_forever()
