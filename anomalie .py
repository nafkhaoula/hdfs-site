import json, os
import pandas as pd

# ===== CHANGE HERE =====
NAME = "HDFS Anomaly Detection"
ACCENT = "#6366f1"
# =======================

ae = pd.read_csv("results/autoencoder_predictions.csv")
comp = pd.read_csv("results/model_comparison.csv")
bad = ae[ae.Prediction == 1].sort_values("Error", ascending=False)
path = "results/anomaly_explanations.csv"
expl = pd.read_csv(path) if os.path.exists(path) else pd.DataFrame(columns=["BlockId", "Explanation"])

data = {
    "total": len(ae),
    "rows": [[b, round(float(e), 4)] for b, e in zip(bad.BlockId, bad.Error)],
    "models": comp[["Model", "Precision", "Recall", "F1"]].to_dict("records"),
    "expl": expl[["BlockId", "Explanation"]].to_dict("records"),
}

PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>__NAME__</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;800&display=swap" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/marked@12.0.2/marked.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/dompurify@3.1.6/dist/purify.min.js"></script>
<style>
:root{--a:__ACCENT__}
body{font-family:'Plus Jakarta Sans',sans-serif;background:#f5f6fc;color:#161b33}
aside{background:#12162b;min-height:100vh}
aside button{display:block;width:100%;text-align:left;border:0;background:none;color:#b9bfda;padding:12px 16px;border-radius:12px;margin-bottom:6px;font-weight:600}
aside button:hover{background:#ffffff14;color:#fff}
aside button.on{background:var(--a);color:#fff}
.box{background:#fff;border-radius:20px;padding:24px;box-shadow:0 12px 32px #161b3312}
h1{font-weight:800}
.num{font-size:2.4rem;font-weight:800;color:var(--a)}
.btn-a{background:var(--a);color:#fff;border-radius:12px;font-weight:600}
.btn-a:hover{background:#161b33;color:#fff}
.progress-bar{background:var(--a)}
.pre{white-space:pre-wrap}.md h1,.md h2,.md h3{font-size:1.15rem;font-weight:800;margin-top:1rem}
section{display:none}section.on{display:block}
@media(max-width:767px){aside{min-height:auto}aside button{display:inline-block;width:auto;padding:8px 12px}}
</style></head><body><div class="container-fluid"><div class="row">
<aside class="col-md-3 col-lg-2 p-3"><h5 class="text-white fw-bold mb-4">🛡️ Menu</h5>
<button class="on" data-p="home">🏠 Home</button><button data-p="anom">🚨 Anomalies</button>
<button data-p="comp">📊 Comparison</button><button data-p="expl">📝 Explanations</button>
<button data-p="ask">💬 Question</button></aside>
<main class="col-md-9 col-lg-10 p-4 p-lg-5"><h1 class="mb-4">__NAME__</h1>

<section id="home" class="on"><p>HDFS log blocks analysed with an Autoencoder.</p><div class="row g-3" id="cards"></div></section>

<section id="anom"><div class="box"><input id="q" class="form-control mb-3" placeholder="🔍 Search a Block ID">
<label>Rows to show: <b id="nv">50</b></label><input id="n" type="range" class="form-range" min="10" max="500" step="10" value="50">
<button id="dl" class="btn btn-a mb-3">⬇️ Download CSV</button>
<div class="table-responsive"><table class="table table-hover"><thead><tr><th>Block ID</th><th>Reconstruction error</th></tr></thead><tbody id="t"></tbody></table></div></div></section>

<section id="comp"><p>Results on the test set.</p><div class="row g-3" id="models"></div></section>

<section id="expl"><div id="list"></div></section>

<section id="ask"><div class="box">
<input id="key" type="password" class="form-control mb-3" placeholder="Your own Gemini API key">
<input id="bid" class="form-control mb-3" placeholder="Block ID (optional)">
<textarea id="ques" class="form-control mb-3" rows="3" placeholder="Your question"></textarea>
<button id="send" class="btn btn-a">Send</button><div id="ans" class="md mt-3"></div></div></section>
</main></div></div>
<script>
const D = __DATA__;
const $ = id => document.getElementById(id);
const md = (e, t) => { e.innerHTML = DOMPurify.sanitize(marked.parse(t)); };
const el = (tag, cls, text) => { const e = document.createElement(tag); e.className = cls || ""; if (text !== undefined) e.textContent = text; return e; };

document.querySelectorAll("aside button").forEach(b => b.onclick = () => {
  document.querySelectorAll("aside button, section").forEach(x => x.classList.remove("on"));
  b.classList.add("on"); $(b.dataset.p).classList.add("on");
});

[["Blocks analysed", D.total], ["Anomalies detected", D.rows.length], ["Normal blocks", D.total - D.rows.length]].forEach(([k, v]) => {
  const c = el("div", "col-md-4"), box = el("div", "box");
  box.append(el("div", "text-secondary", k), el("div", "num", v.toLocaleString("en-US")));
  c.append(box); $("cards").append(c);
});

const filtered = () => D.rows.filter(r => r[0].includes($("q").value.trim())).slice(0, +$("n").value);
function draw() {
  $("nv").textContent = $("n").value;
  $("t").replaceChildren(...filtered().map(r => { const tr = el("tr"); tr.append(el("td", "", r[0]), el("td", "", r[1])); return tr; }));
}
$("q").oninput = $("n").oninput = draw; draw();
$("dl").onclick = () => {
  const a = el("a");
  a.href = URL.createObjectURL(new Blob(["BlockId,Error\n" + filtered().join("\n")], {type: "text/csv"}));
  a.download = "anomalies.csv"; a.click();
};

D.models.forEach(m => {
  const c = el("div", "col-md-6"), box = el("div", "box");
  box.append(el("h4", "fw-bold", m.Model));
  ["Precision", "Recall", "F1"].forEach(k => {
    const bar = el("div", "progress"), fill = el("div", "progress-bar");
    fill.style.width = m[k] * 100 + "%"; bar.append(fill);
    box.append(el("div", "mt-3 mb-1", k + ": " + (m[k] * 100).toFixed(1) + "%"), bar);
  });
  c.append(box); $("models").append(c);
});

if (!D.expl.length) $("list").append(el("div", "box", "No saved explanations yet."));
D.expl.forEach(x => {
  const d = el("details", "box mb-3");
  const body = el("div", "md mt-3"); md(body, x.Explanation);
  d.append(el("summary", "fw-bold", x.BlockId), body); $("list").append(d);
});

$("send").onclick = async () => {
  if (!$("key").value || !$("ques").value) { $("ans").textContent = "Enter your API key and a question."; return; }
  $("ans").textContent = "Gemini is thinking...";
  const row = D.rows.find(r => r[0] === $("bid").value.trim());
  const text = "You are an HDFS log analysis assistant. Do not invent facts. " +
    (row ? "Block " + row[0] + " was flagged as an anomaly, reconstruction error " + row[1] + ". " : "") + "Question: " + $("ques").value;
  try {
    const r = await fetch("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash:generateContent", {
      method: "POST", headers: {"Content-Type": "application/json", "x-goog-api-key": $("key").value},
      body: JSON.stringify({contents: [{parts: [{text}]}]})});
    const j = await r.json();
    if (!r.ok) throw new Error(j.error.message);
    md($("ans"), j.candidates[0].content.parts.map(p => p.text || "").join(""));
  } catch (e) { $("ans").textContent = "Error: " + e.message; }
};
</script></body></html>"""

html = (PAGE.replace("__NAME__", NAME).replace("__ACCENT__", ACCENT)
            .replace("__DATA__", json.dumps(data).replace("</", "<\\/")))
open("anomalie.html", "w", encoding="utf-8").write(html)
print("anomalie.html created")
