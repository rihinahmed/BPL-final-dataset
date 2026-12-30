"""Rebuild the data figures and data tables used in the BPL dataset paper.

Usage (from the repository root):
    python code/make_assets.py
    python code/make_assets.py "BPL_final_dataset (2).xlsx"

Needs: pandas, numpy, matplotlib, openpyxl.
Writes: output/figures/*.pdf and output/tables/*.tex
"""
import os
import sys
from pathlib import Path

import pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
wb = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "BPL_final_dataset (2).xlsx"
if not wb.exists():
    sys.exit(f"File not found: {wb}\nRun from the repository root or pass the workbook path.")
OUT = ROOT / "output"
(OUT / "figures").mkdir(parents=True, exist_ok=True)
(OUT / "tables").mkdir(parents=True, exist_ok=True)
os.chdir(OUT)

print(f"Reading {wb.name} ...")
sheets = pd.read_excel(wb, sheet_name=["BPL_final", "matches", "pitch_report_venues"])
b, m = sheets["BPL_final"], sheets["matches"]
pv = sheets["pitch_report_venues"]
reg = b[b.is_super_over == 0]
short = {"V01": "Mirpur", "V02": "Zahur Ahmed", "V03": "Khulna",
         "V04": "Chittagong St.", "V05": "Sylhet"}
tot = reg.groupby(["match_id", "innings"]).total_runs.sum().unstack()
m = m.set_index("match_id"); m["first"] = tot[1]
m["mon"] = m.date.dt.month
plt.rcParams.update({"font.size": 8, "font.family": "serif", "pdf.fonttype": 42})

def save(name):
    plt.tight_layout(); plt.savefig(f"figures/{name}.pdf"); plt.close()

def table(name, caption, spec, head, rows, note="", star=False):
    env = "table*" if star else "table"
    body = "\n".join(" & ".join(str(c) for c in r) + r" \\" for r in rows)
    open(f"tables/{name}.tex", "w").write(
        f"\\begin{{{env}}}[!t]\n\\caption{{{caption}}}\n\\label{{tab:{name[4:]}}}\n"
        f"\\centering\\footnotesize\\setlength{{\\tabcolsep}}{{3.5pt}}\n"
        f"\\begin{{tabular}}{{{spec}}}\n\\toprule\n{head} \\\\\n\\midrule\n{body}\n"
        f"\\bottomrule\n\\end{{tabular}}\n\\end{{{env}}}\n")

# season results
rows = []
for s, g in m.groupby("season"):
    d = g[g.result_type != "tie"]
    r = reg[reg.match_id.isin(g.index)]
    rows.append([s, len(g), f"{g[g.dls_applied==0]['first'].mean():.1f}",
                 f"{r.total_runs.sum()/r.is_legal_delivery.sum()*6:.2f}",
                 f"{(r.boundary_type==6).sum()/len(g):.1f}",
                 f"{100*(g.toss_decision=='field').mean():.0f}",
                 f"{100*(d.result_type=='wickets').mean():.0f}"])
table("tab_season", "Scoring and results by season. First-innings averages leave out matches with a revised target. Chase wins are a share of matches that were not tied.",
      "lrrrrrr", "Season & Matches & 1st inn. & Run rate & Sixes per match & Field \\% & Chase win \\%", rows, star=True)

# phases
rows = []
for k, lab in [("PP", "Powerplay (1 to 6)"), ("middle", "Middle (7 to 15)"), ("death", "Death (16 to 20)")]:
    r = reg[reg.phase == k]; legal = r.is_legal_delivery.sum()
    rows.append([lab, f"{legal:,}", f"{r.total_runs.sum()/legal*6:.2f}",
                 f"{100*r.is_wicket.sum()/legal:.2f}",
                 f"{100*r.is_boundary.sum()/legal:.1f}", f"{100*r.is_dot.sum()/legal:.1f}"])
table("tab_phase", "Scoring by phase, super overs excluded. The last three columns are events per 100 legal balls. Events on wides and no-balls are counted in the numerators.",
      "lrrrrr", "Phase (overs) & Legal balls & Run rate & Wkts & Bound. & Dots", rows, star=True)

# wickets
w = b.wicket_type.value_counts()
table("tab_wickets", "Values of the wicket\\_type column over all deliveries, super overs included.",
      "lr", "Value & Deliveries", [[k, f"{v:,}"] for k, v in w.items()])

# months
names = {11: "November", 12: "December", 1: "January", 2: "February", 3: "March"}
rows = []
for k in [11, 12, 1, 2, 3]:
    g = m[m.mon == k]
    rows.append([names[k], len(g)] + [f"{g[c].mean():.1f}" for c in
                ["wx_temperature_c", "wx_humidity_pct", "wx_dew_point_c", "wx_dew_spread_c"]])
table("tab_month", "Mean weather values by month of the match date. March holds a single match, the 2023/24 final.",
      "lrrrrr", "Month & Matches & Temp. ($^\\circ$C) & Humid. (\\%) & Dew pt. ($^\\circ$C) & Spread ($^\\circ$C)", rows)

# dew spread and chasing
d = m[m.result_type != "tie"].copy()
d["chase"] = (d.result_type == "wickets").astype(int)
d["bin"] = pd.qcut(d.wx_dew_spread_c, 3)
rows = []
for k, g in d.groupby("bin", observed=True):
    n, p, z = len(g), g.chase.mean(), 1.96
    c = (p + z*z/(2*n)) / (1 + z*z/n)
    h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
    rows.append([f"{g.wx_dew_spread_c.min():.1f} to {g.wx_dew_spread_c.max():.1f}", n,
                 int(g.chase.sum()), f"{100*p:.1f}", f"{100*(c-h):.1f} to {100*(c+h):.1f}"])
table("tab_dew", "Share of matches won by the chasing side, in thirds of the dew spread. Tied matches are left out. The interval is the 95\\% Wilson interval.",
      "lrrrr", "Dew spread ($^\\circ$C) & Matches & Chase wins & \\% & Interval", rows)

seasons = sorted(m.season.unique())
def lines(name, series, ylabel):
    plt.figure(figsize=(3.45, 2.2))
    for lab, y in series: plt.plot(range(len(y)), y, marker="o", ms=3, label=lab)
    plt.xticks(range(len(seasons)), seasons, rotation=60); plt.ylabel(ylabel)
    if len(series) > 1: plt.legend(frameon=False, ncol=3, fontsize=7)
    save(name)
rr = []
for k, lab in [("PP", "Powerplay"), ("middle", "Middle"), ("death", "Death")]:
    r = reg[reg.phase == k].groupby("season")
    rr.append((lab, r.total_runs.sum()/r.is_legal_delivery.sum()*6))
lines("fig_phase_season", rr, "Runs per over")

plt.figure(figsize=(3.45, 2.2))
o = reg.groupby("over"); y = o.total_runs.sum()/o.is_legal_delivery.sum()*6
plt.bar(y.index, y.values, color="#555"); plt.xticks(range(1, 21)); plt.xlabel("Over"); plt.ylabel("Runs per over")
save("fig_overs")

plt.figure(figsize=(3.45, 2.2))
plt.hist(m[m.dls_applied == 0]["first"], bins=range(40, 261, 10), color="#888", edgecolor="black")
plt.xlabel("First-innings total"); plt.ylabel("Matches"); save("fig_totals")

fig, ax = plt.subplots(2, 2, figsize=(7, 3.8))
for a, c, lab in zip(ax.flat, ["wx_temperature_c", "wx_humidity_pct", "wx_dew_spread_c", "wx_cloud_cover_pct"],
                     ["Temperature (deg C)", "Relative humidity (%)", "Dew spread (deg C)", "Cloud cover (%)"]):
    a.hist(m[c], bins=20, color="#888", edgecolor="black"); a.set_xlabel(lab); a.set_ylabel("Matches")
save("fig_weather")

print(f"Saved figures to {OUT / 'figures'} and tables to {OUT / 'tables'}")
