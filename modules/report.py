"""
Report Generator Module
Generates HTML analysis reports for phishing detection results.
"""

from datetime import datetime


SEVERITY_COLORS = {
    "CRITICAL": "#c0152a",
    "HIGH":     "#e05c00",
    "MEDIUM":   "#c9943a",
    "LOW":      "#4a9a6a",
}


class ReportGenerator:

    def generate(self, email: dict, result: dict, output_path: str = "report.html"):
        """Generate a single-email analysis HTML report."""
        scan_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        risk = result["risk_level"]
        color = SEVERITY_COLORS.get(risk, "#5a7a9a")
        prediction = result["prediction"]
        confidence = result["confidence"]
        flags = result.get("heuristic_flags", {})

        flags_html = ""
        for key, val in flags.items():
            flags_html += f'<tr><td>{key.replace("_", " ").title()}</td><td style="color:var(--gold)">{val}</td></tr>'

        if not flags_html:
            flags_html = '<tr><td colspan="2" style="opacity:0.5">No heuristic flags triggered</td></tr>'

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<title>Phishing Analysis Report</title>
<style>
  :root {{
    --bg:#0f0408; --bg2:#140608; --bg3:#1a080c;
    --red:#c0152a; --gold:#c9943a; --bone:#e8dcc8; --bone-dim:#9a8f7e;
    --border:rgba(192,21,42,0.25);
  }}
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{ background:var(--bg); color:var(--bone-dim); font-family:'Courier New',monospace; font-size:14px; padding:48px; }}
  h1 {{ color:var(--bone); font-size:24px; letter-spacing:4px; margin-bottom:8px; }}
  .meta {{ font-size:11px; letter-spacing:2px; margin-bottom:32px; }}
  .meta span {{ color:var(--gold); }}
  .verdict {{
    border:2px solid {color};
    background:rgba(0,0,0,0.3);
    padding:32px;
    margin-bottom:32px;
    display:flex;
    align-items:center;
    justify-content:space-between;
    flex-wrap:wrap;
    gap:16px;
  }}
  .verdict-label {{ font-size:11px; letter-spacing:3px; color:var(--bone-dim); }}
  .verdict-value {{ font-size:42px; font-weight:bold; color:{color}; letter-spacing:4px; }}
  .verdict-conf {{ font-size:13px; color:var(--bone-dim); }}
  .verdict-conf span {{ color:{color}; font-size:28px; font-weight:bold; }}
  .section {{ margin-bottom:32px; }}
  h2 {{ color:var(--bone); font-size:12px; letter-spacing:4px; border-bottom:1px solid var(--border); padding-bottom:10px; margin-bottom:16px; }}
  table {{ width:100%; border-collapse:collapse; }}
  th {{ background:var(--bg3); color:var(--gold); font-size:10px; letter-spacing:2px; padding:10px 16px; text-align:left; border:1px solid var(--border); }}
  td {{ padding:10px 16px; border:1px solid rgba(192,21,42,0.1); vertical-align:top; }}
  .email-body {{ background:var(--bg2); border:1px solid var(--border); padding:20px; white-space:pre-wrap; font-size:13px; color:var(--bone-dim); max-height:300px; overflow-y:auto; }}
  .prob-bar {{ background:var(--bg3); height:8px; border-radius:0; margin-top:6px; }}
  .prob-fill {{ height:8px; background:{color}; }}
</style>
</head>
<body>
<h1>PHISHING DETECTOR // ANALYSIS REPORT</h1>
<div class="meta">ANALYZED: <span>{scan_time}</span> &nbsp;|&nbsp; ENGINE: RandomForest + TF-IDF</div>

<div class="verdict">
  <div>
    <div class="verdict-label">VERDICT</div>
    <div class="verdict-value">{prediction}</div>
    <div class="verdict-label" style="margin-top:4px">RISK LEVEL: <span style="color:{color}">{risk}</span></div>
  </div>
  <div style="text-align:right">
    <div class="verdict-conf">Confidence<br/><span>{confidence}%</span></div>
    <div class="prob-bar" style="width:200px;margin-top:8px">
      <div class="prob-fill" style="width:{confidence}%"></div>
    </div>
  </div>
</div>

<div class="section">
  <h2>EMAIL DETAILS</h2>
  <table>
    <tr><th>FIELD</th><th>VALUE</th></tr>
    <tr><td>From</td><td>{email.get('sender','—')}</td></tr>
    <tr><td>Subject</td><td>{email.get('subject','—')}</td></tr>
    <tr><td>Phishing Probability</td><td style="color:var(--red)">{result['phishing_probability']}%</td></tr>
    <tr><td>Legitimate Probability</td><td style="color:#4a9a6a">{result['legitimate_probability']}%</td></tr>
  </table>
</div>

<div class="section">
  <h2>HEURISTIC FLAGS</h2>
  <table>
    <tr><th>FEATURE</th><th>VALUE</th></tr>
    {flags_html}
  </table>
</div>

<div class="section">
  <h2>EMAIL BODY</h2>
  <div class="email-body">{email.get('body','—')[:2000]}</div>
</div>

</body>
</html>"""

        with open(output_path, "w") as f:
            f.write(html)
        print(f"[+] Report saved to {output_path}")