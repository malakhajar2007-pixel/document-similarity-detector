# -*- coding: utf-8 -*-
"""
Created on Tue Nov 24 21:04:46 2026

@author: Malak
"""

from flask import Flask, request, jsonify, render_template_string
from main import analyze, label_for, find_shared_words, explain_pair
app = Flask(__name__)

PAGE = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Document Similarity Detector</title>
<style>
  body { font-family: Arial, sans-serif; max-width: 900px; margin: 30px auto; padding: 0 15px; }
  #drop { border: 3px dashed #888; border-radius: 10px; padding: 40px; text-align: center; color: #555; cursor: pointer; }
  #drop.over { background: #eef6ff; border-color: #2a7ae2; }
  table { border-collapse: collapse; width: 100%; margin-top: 20px; }
  th, td { border: 1px solid #ccc; padding: 8px; text-align: left; }
  th { background: #f2f2f2; }
  .High { color: #c0392b; font-weight: bold; }
  .Moderate { color: #d68910; font-weight: bold; }
  .Low { color: #27ae60; }
  .bar { background: #2a7ae2; height: 16px; }
  mark { background: #ffe066; }
  .pair { cursor: pointer; color: #2a7ae2; }
</style>
</head>
<body>
<h1>Document Similarity Detector</h1>
<div id="drop">Drag and drop .txt files here, or click to choose
  <input type="file" id="files" multiple accept=".txt" style="display:none">
</div>
<p id="status"></p>
<div id="chart"></div>
<div id="heatmap"></div>
<div id="compare"></div>
<div id="results"></div>

<script>
const drop = document.getElementById("drop");
const input = document.getElementById("files");
let savedFiles = null;

drop.onclick = () => input.click();
drop.ondragover = e => { e.preventDefault(); drop.classList.add("over"); };
drop.ondragleave = () => drop.classList.remove("over");
drop.ondrop = e => { e.preventDefault(); drop.classList.remove("over"); send(e.dataTransfer.files); };
input.onchange = () => send(input.files);

function highlight(words, marked) {
  let out = "";
  for (let i = 0; i < words.length; i++) {
    out += marked[i] ? "<mark>" + words[i] + "</mark> " : words[i] + " ";
  }
  return out;
}

function showPair(a, b) {
  const data = new FormData();
  for (const f of savedFiles) data.append("files", f);
  data.append("a", a);
  data.append("b", b);
  fetch("/compare", { method: "POST", body: data })
    .then(r => r.json())
    .then(res => {
      document.getElementById("compare").innerHTML =
        "<h2>" + a + " vs " + b + "</h2>" + "<p style='background:#f2f2f2;padding:10px;border-radius:6px'>" + res.explanation + "</p>" +
        "<div style='display:flex;gap:20px'>" +
        "<div style='flex:1'><b>" + a + "</b><p>" + highlight(res.a, res.ma) + "</p></div>" +
        "<div style='flex:1'><b>" + b + "</b><p>" + highlight(res.b, res.mb) + "</p></div></div>";
      document.getElementById("compare").scrollIntoView();
    });
}

function send(files) {
  savedFiles = Array.from(files);
  const data = new FormData();
  for (const f of savedFiles) data.append("files", f);
  document.getElementById("status").innerText = "Analyzing " + savedFiles.length + " files...";
  fetch("/analyze", { method: "POST", body: data })
    .then(r => r.json())
    .then(show);
}
function drawHeatmap(names, rows) {
  const n = names.length;
  const index = {};
  names.forEach((name, i) => { index[name] = i; });

  // grid[i][j] = score between document i and j
  const grid = [];
  for (let i = 0; i < n; i++) {
    grid.push(new Array(n).fill(0));
    grid[i][i] = 1;
  }
  rows.forEach(r => {
    grid[index[r.a]][index[r.b]] = r.multi;
    grid[index[r.b]][index[r.a]] = r.multi;
  });

  let html = "<h2>Similarity heatmap (multi-scale)</h2>";
  html += "<table style='border-collapse:collapse;font-size:11px'><tr><td></td>";
  names.forEach(name => { html += "<td>" + name.replace('.txt','').replace('doc','') + "</td>"; });
  html += "</tr>";
  for (let i = 0; i < n; i++) {
    html += "<tr><td>" + names[i].replace('.txt','').replace('doc','') + "</td>";
    for (let j = 0; j < n; j++) {
      const v = grid[i][j];
      const green_blue = Math.round(255 - v * 200);
      html += "<td title='" + names[i] + " vs " + names[j] + ": " + v.toFixed(2) +
        "' style='width:24px;height:24px;border:1px solid #fff;background:rgb(255," +
        green_blue + "," + green_blue + ")'></td>";
    }
    html += "</tr>";
  }
  html += "</table><p style='font-size:12px'>White = unrelated, red = very similar. Hover a square to see the score.</p>";
  document.getElementById("heatmap").innerHTML = html;
}

function show(res) {
  if (res.error) { document.getElementById("status").innerText = res.error; return; }
  document.getElementById("status").innerText = "Loaded " + res.count + " documents. Click a pair to see the copied text.";

  let html = "<table><tr><th>#</th><th>Pair</th><th>Jaccard</th><th>Containment</th><th>Multi-scale</th><th>Bar</th><th>Label</th></tr>";
  res.rows.forEach((r, i) => {
    html += "<tr><td>" + (i + 1) + "</td>" +
      "<td class='pair' data-a='" + r.a + "' data-b='" + r.b + "'>" + r.a + " vs " + r.b + "</td>" +
      "<td>" + r.jac.toFixed(2) + "</td><td>" + r.con.toFixed(2) + "</td><td>" + r.multi.toFixed(2) + "</td>" +
      "<td><div class='bar' style='width:" + Math.round(r.multi * 100) + "px'></div></td>" +
      "<td class='" + r.label.split(' ')[0] + "'>" + r.label + "</td></tr>";
  });

  let chart = "<h2>Top 10 pairs: Jaccard vs Multi-scale</h2>";
  res.rows.slice(0, 10).forEach(r => {
    chart += "<div style='margin:8px 0'><b>" + r.a.replace('.txt','') + " vs " + r.b.replace('.txt','') + "</b>" +
      "<div style='background:#999;height:12px;width:" + Math.round(r.jac * 300) + "px'></div>" +
      "<div style='background:#2a7ae2;height:12px;width:" + Math.round(r.multi * 300) + "px'></div></div>";
  });
  chart += "<p><span style='color:#999'>■ Jaccard</span> &nbsp; <span style='color:#2a7ae2'>■ Multi-scale</span></p>";
  document.getElementById("chart").innerHTML = chart;
  drawHeatmap(res.names, res.rows);

  document.getElementById("results").innerHTML = html + "</table>";

  document.querySelectorAll(".pair").forEach(cell => {
    cell.onclick = () => showPair(cell.dataset.a, cell.dataset.b);
  });
}
</script>
</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(PAGE)


@app.route("/analyze", methods=["POST"])
def analyze_route():
    documents = []
    for f in request.files.getlist("files"):
        text = f.read().decode("utf-8", errors="ignore")
        documents.append([f.filename, text])
    if len(documents) < 2:
        return jsonify({"error": "Please upload at least 2 .txt files."})

    ranked = analyze(documents)
    rows = []
    for multi, a, b, jac, con in ranked:
        rows.append({"a": a, "b": b, "jac": jac, "con": con,
                     "multi": multi, "label": label_for(multi)})
    names = [d[0] for d in documents]
    return jsonify({"count": len(documents), "rows": rows, "names": names})

@app.route("/compare", methods=["POST"])
def compare_route():
    name_a = request.form["a"]
    name_b = request.form["b"]
    text_a = ""
    text_b = ""
    for f in request.files.getlist("files"):
        if f.filename == name_a:
            text_a = f.read().decode("utf-8", errors="ignore")
        elif f.filename == name_b:
            text_b = f.read().decode("utf-8", errors="ignore")
    words_a, marked_a = find_shared_words(text_a, text_b)
    words_b, marked_b = find_shared_words(text_b, text_a)
    explanation = explain_pair(text_a, text_b)
    return jsonify({"a": words_a, "ma": marked_a, "b": words_b, "mb": marked_b,
                    "explanation": explanation})

if __name__ == "__main__":
    app.run(debug=False)