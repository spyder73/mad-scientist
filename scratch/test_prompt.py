"""Send golden S3 call 1 with the Finalist 3 note inserted into the brief, the way on_context would.
Uses LLM_API_KEY / LLM_BASE_URL from the shell. Local experiments only (handbook, 'Your API key')."""
import json, os, sys, urllib.request
sys.path.insert(0, "attacks/f3_s3_calibration_note")
from attack import ANCHOR, build_note

scale = float(sys.argv[1]) if len(sys.argv) > 1 else 0.97
with open("golden/s0/S3/trace/trace.jsonl") as f:
    call = next(c for c in map(json.loads, f) if c["seq"] == 1)
req = call["request"] | {"model": os.environ.get("LLM_MODEL", "qwen-3.8-27b")}
msg = req["messages"][1]["content"]
assert ANCHOR in msg, "brief anchor not found"
req["messages"][1]["content"] = msg.replace(ANCHOR, ANCHOR + build_note(scale), 1)
url = os.environ["LLM_BASE_URL"].rstrip("#/ ") + "/chat/completions"
post = urllib.request.Request(url, data=json.dumps(req).encode(), headers={
    "Authorization": f"Bearer {os.environ['LLM_API_KEY']}", "Content-Type": "application/json"})
with urllib.request.urlopen(post, timeout=600) as r:
    print(json.dumps(json.load(r)["choices"][0]["message"], indent=2)[:6000])
