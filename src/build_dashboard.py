"""Put the analysis results into the HTML dashboard (one self-contained file). Author: Abdirisak Omar"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
data = json.loads((ROOT / "output" / "summary.json").read_text())
html = (ROOT / "src" / "dashboard_template.html").read_text().replace("__DATA__", json.dumps(data))
(ROOT / "index.html").write_text(html)
print("wrote index.html")
