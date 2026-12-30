"""Run the 19 automatic checks reported in the BPL dataset paper.

Usage (from the repository root):
    python code/validate.py
    python code/validate.py "BPL_final_dataset (2).xlsx" BPL_images_by_match.zip

Needs: pandas, openpyxl.
Writes: code/validation_results.csv
"""
import sys
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
wb = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "BPL_final_dataset (2).xlsx"
zp = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "BPL_images_by_match.zip"
out_csv = Path(__file__).resolve().parent / "validation_results.csv"

for f in (wb, zp):
    if not f.exists():
        sys.exit(f"File not found: {f}\nRun the script from the repository root "
                 "or pass the workbook and zip paths as arguments.")

print(f"Reading {wb.name} (this takes a minute, the ball table has 111,232 rows)...")
sheets = pd.read_excel(wb, sheet_name=["BPL_final", "matches", "images", "players"])
b, m, im, pl = (sheets[s] for s in ["BPL_final", "matches", "images", "players"])
names = set(zipfile.ZipFile(zp).namelist())

mi = m.set_index("match_id")
reg = b[b.is_super_over == 0]
tot = reg.groupby(["match_id", "innings"]).total_runs.sum().unstack()
inn = b.groupby(["match_id", "innings"])
legal = reg.groupby("match_id").is_legal_delivery.sum()
rate = reg.groupby("match_id").total_runs.sum() / legal * 6
out = []


def check(name, tested, failed, detail=None):
    out.append((name, int(tested), int(failed)))
    if detail is not None and int(failed) > 0:
        print(f"  -> failing rows for '{name}':\n{detail}")


# Ball-by-ball table
check("Runs off the bat plus extras equal total runs", len(b),
      (b.runs_batter + b.extras != b.total_runs).sum())
check("No repeated key (match, innings, ball sequence)", len(b),
      b.duplicated(["match_id", "innings", "ball_seq"]).sum())
check("No innings with more than ten wickets", inn.ngroups,
      (inn.is_wicket.sum() > 10).sum())
check("Legal balls within the 20-over limit", inn.ngroups,
      (inn.is_legal_delivery.sum() > 120).sum())

# Match results. Revised-target (DLS) and tied matches are left out of the margin check.
s = mi[(mi.dls_applied == 0) & mi.result_type.isin(["runs", "wickets"])]
t = tot.loc[s.index]
wk = b[b.innings == 2].groupby("match_id").is_wicket.sum().loc[s.index]
bad = (((s.result_type == "runs") & (t[1] - t[2] != s.margin)) |
       ((s.result_type == "wickets") & (10 - wk != s.margin)))
detail = pd.DataFrame({"season": s.season, "result_type": s.result_type,
                       "stored_margin": s.margin, "first_innings": t[1],
                       "second_innings": t[2], "chase_wickets_lost": wk})[bad]
check("Winning margin agrees with the deliveries", len(s), bad.sum(), detail)
s = mi[mi.dls_applied == 0]
check("Target equals first-innings total plus one", len(s),
      (s.target_runs != tot.loc[s.index, 1] + 1).sum())

# Weather
num = ["wx_temperature_c", "wx_humidity_pct", "wx_dew_point_c", "wx_dew_spread_c",
       "wx_wind_speed_kmh", "wx_wind_dir_deg", "wx_cloud_cover_pct",
       "wx_precipitation_mm"]
check("All eight numeric weather fields present", m[num].size,
      m[num].isna().sum().sum())
p = m[["wx_humidity_pct", "wx_cloud_cover_pct"]]
check("Humidity and cloud cover between 0 and 100", p.size,
      ((p < 0) | (p > 100)).sum().sum())
check("Rain not negative", len(m), (m.wx_precipitation_mm < 0).sum())
check("Dew point not above air temperature", len(m),
      (m.wx_dew_point_c > m.wx_temperature_c).sum())
check("Dew spread equals temperature minus dew point (0.11 tolerance)", len(m),
      ((m.wx_temperature_c - m.wx_dew_point_c - m.wx_dew_spread_c).abs() > 0.11).sum())

# Pitch labels: up to 7.0 runs per over is bowling-friendly, above 8.5 is batting-friendly
r = m.pitch_match_run_rate
lab = r.map(lambda v: "Bowling-friendly" if v <= 7 else
            "Balanced" if v <= 8.5 else "Batting-friendly")
check("Pitch label agrees with stored run rate", len(m),
      (lab != m.pitch_condition).sum())
check("Stored run rate agrees with deliveries (0.05 tolerance)", len(m),
      ((rate.loc[mi.index] - mi.pitch_match_run_rate).abs() > 0.05).sum())
c = m.groupby("season").size()
check("Season match counts agree", len(c),
      (m.groupby("season").season_matches_in_files.first() != c).sum())

# Players
ids = set(b.batter_id) | set(b.bowler_id) | set(b.non_striker_id)
check("Every batter, bowler and non-striker id in players", len(ids),
      len(ids - set(pl.player_id)))

# Photographs
li = im[im.match_id.notna()]
check("Every linked photo points to a match", len(li),
      (~li.match_id.isin(m.match_id)).sum())
check("Every photo path exists in the archive", len(im),
      (~im.image_path.isin(names)).sum())
check("Linked photo season equals match season", len(li),
      (li.season.values != mi.loc[li.match_id.astype(int), "season"].values).sum())
n = li.groupby(li.match_id.astype(int)).size().reindex(m.match_id, fill_value=0)
check("Image count per match agrees with images sheet", len(m),
      (n.values != m.image_count.values).sum())

print()
for name, tested, failed in out:
    print(f"{'PASS' if failed == 0 else 'FAIL'}  {name}: tested {tested}, failed {failed}")
print(f"\n{len(out)} checks, {sum(f > 0 for _, _, f in out)} with failures")
pd.DataFrame(out, columns=["check", "tested", "failed"]).to_csv(out_csv, index=False)
print(f"Saved {out_csv}")
