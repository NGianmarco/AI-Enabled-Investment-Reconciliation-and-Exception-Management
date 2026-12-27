"""Build a standalone HTML report from the verified control output; no network dependencies."""
from pathlib import Path
import json
HERE=Path(__file__).resolve().parent
data=json.loads((HERE/"results/dashboard_data.json").read_text())
template=(HERE/"dashboard_template.html").read_text()
payload=json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
assert template.count("__DATA__")==1
target=HERE.parent/"docs/control-center.html"
target.write_text(template.replace("__DATA__",payload),encoding="utf-8")
print("Dashboard built:",target)
