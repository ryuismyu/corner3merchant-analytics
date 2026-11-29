"""Luka: MVP or Ball Hog?  Builds every chart for the analysis from the files in data/.

Run from the repo root:  python analyses/01-luka-mvp-or-ball-hog/charts.py
"""
from pathlib import Path
import sys

import pandas as pd
import matplotlib.pyplot as plt
from adjustText import adjust_text

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from c3m import metrics as m                                   # noqa: E402
from c3m.viz import Theme, TEAM_COLORS, BG, FG, MUTED, SHADE, HEAD, style_axes, ring_points  # noqa: E402

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
T = Theme(accent=TEAM_COLORS["LAL"], tag="LUKA  /  MVP OR BALL HOG?", out_dir=HERE / "charts")
ACCENT = T.accent
SUBJECT = "Luka Dončić"
SRC_BR = "Data: Basketball Reference · 2026-27 through Nov 25 (~20 games)"

# ── load ──────────────────────────────────────────────────────────────────────
top = pd.read_csv(DATA / "top30_usage_seasons.csv")
SHORT = {"Jermaine O'Neal": "J. O'Neal", "Shai Gilgeous-Alexander": "SGA", "Luka Dončić": "Luka",
         "Victor Wembanyama": "Wemby", "Giannis Antetokounmpo": "Giannis"}
top["label"] = [f"{SHORT.get(p, p.split()[-1])} '{s[-2:]}" for p, s in zip(top["player"], top["season"])]
hl = top["player"].eq(SUBJECT)


# ═════ 1. Usage vs era-adjusted efficiency ═════
# Label rules: every season of the subject, every "ball-hog zone" season (below-average
# efficiency), and a few named benchmarks. Everything else stays an unlabeled grey dot.
KEY = {("Russell Westbrook", "2016-17"), ("James Harden", "2018-19"), ("Michael Jordan", "1986-87"),
       ("Joel Embiid", "2022-23"), ("Shai Gilgeous-Alexander", "2026-27"), ("Victor Wembanyama", "2026-27")}
NUDGE = {("Luka Dončić", "2019-20"): (-40, 16), ("Luka Dončić", "2022-23"): (-125, 12),
         ("Luka Dončić", "2020-21"): (12, 16), ("Michael Jordan", "1986-87"): (14, 12),
         ("Shai Gilgeous-Alexander", "2026-27"): (10, -3), ("Russell Westbrook", "2016-17"): (-150, 14)}
labeled = top[hl | (top["rts"] < 0) | top.apply(lambda r: (r["player"], r["season"]) in KEY, axis=1)]

fig, ax = T.figure()
ylo, yhi = top["rts"].min() - 1, top["rts"].max() + 1
ax.set_xlim(top["usg_pct"].min() - 0.3, top["usg_pct"].max() + 1.0); ax.set_ylim(ylo, yhi)
ax.axhspan(ylo, 0, color=SHADE, zorder=0)
ax.axhline(0, color=FG, alpha=0.35, linestyle="--", linewidth=1)
zl = dict(transform=ax.transAxes, color=FG, alpha=0.55, fontsize=16, fontweight="semibold")
ax.text(0.99, 0.97, "HIGH VOLUME + EFFICIENT", ha="right", va="top", **zl)
ax.text(0.99, 0.03, "BALL-HOG ZONE", ha="right", va="bottom", **zl)
ax.scatter(top.loc[~hl, "usg_pct"], top.loc[~hl, "rts"], color=MUTED, s=100, zorder=2)
ax.scatter(top.loc[hl, "usg_pct"], top.loc[hl, "rts"], color=ACCENT, s=280, edgecolor=BG, linewidth=2, zorder=3)
texts, fixed = [], []
for _, r in labeled.iterrows():
    lk = r["player"] == SUBJECT
    st = dict(fontsize=17 if lk else 15, fontweight="semibold" if lk else "regular", color=ACCENT if lk else FG, zorder=4)
    n = NUDGE.get((r["player"], r["season"]))
    if n:
        fixed.append(ax.annotate(r["label"], (r["usg_pct"], r["rts"]), xytext=n, textcoords="offset points",
                                 arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.6), **st))
    else:
        texts.append(ax.text(r["usg_pct"], r["rts"], r["label"], **st))
px, py = ring_points(top, "usg_pct", "rts", hl, 0.09, 0.22)
adjust_text(texts, x=px, y=py, objects=fixed, ax=ax, expand=(1.3, 1.6), force_static=(0.4, 0.8), time_lim=3,
            arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.6))
style_axes(ax, "Usage %", "TS% vs league average (pct. points)")
T.titles(fig, "Luka's usage is historic. So is his efficiency.",
         "Usage vs era-adjusted true shooting · Top 30 usage seasons all-time", SRC_BR)
T.save(fig, "01_usage_vs_efficiency.png")


# ═════ 2. Usage rank (top 10) ═════
bar = top.nlargest(10, "usg_pct").iloc[::-1]
bl = bar["player"].eq(SUBJECT)
fig, ax = T.figure()
ax.barh(bar["label"], bar["usg_pct"], color=[ACCENT if b else MUTED for b in bl], height=0.68)
for y, (v, b) in enumerate(zip(bar["usg_pct"], bl)):
    ax.text(v + 0.5, y, f"{v:.1f}%", va="center", fontsize=17, color=ACCENT if b else FG,
            fontweight="semibold" if b else "regular")
ax.set_xlim(0, bar["usg_pct"].max() + 4)
style_axes(ax, "Usage %")
ax.tick_params(axis="y", labelsize=18)
for t, b in zip(ax.get_yticklabels(), bl):
    t.set_color(ACCENT if b else FG); t.set_fontweight("semibold" if b else "regular")
T.titles(fig, "The highest-usage seasons in NBA history", "Top 10 single seasons by usage %", SRC_BR)
T.save(fig, "02_usage_rank_top10.png", dict(top=0.76, bottom=0.13, left=0.16, right=0.95))


# ═════ 3. Ball security vs creation (AST% vs TOV%) ═════
KEY_TA = {("James Harden", "2018-19"), ("Russell Westbrook", "2016-17"), ("Shai Gilgeous-Alexander", "2026-27"),
          ("Victor Wembanyama", "2026-27"), ("Joel Embiid", "2022-23"), ("Jermaine O'Neal", "2004-05")}
NUDGE_TA = {("Luka Dončić", "2022-23"): (-120, 14), ("Victor Wembanyama", "2026-27"): (-20, -32),
            ("Russell Westbrook", "2016-17"): (-150, 4), ("Luka Dončić", "2026-27"): (16, -28),
            ("James Harden", "2018-19"): (-110, -30)}
avg_tov, avg_ast = top["tov_pct"].mean(), top["ast_pct"].mean()
fig, ax = T.figure()
ax.axvline(avg_tov, color=FG, alpha=0.3, linestyle="--", linewidth=1)
ax.axhline(avg_ast, color=FG, alpha=0.3, linestyle="--", linewidth=1)
ax.scatter(top.loc[~hl, "tov_pct"], top.loc[~hl, "ast_pct"], color=MUTED, s=100, zorder=2)
ax.scatter(top.loc[hl, "tov_pct"], top.loc[hl, "ast_pct"], color=ACCENT, s=280, edgecolor=BG, linewidth=2, zorder=3)
ax.set_xlim(top["tov_pct"].min() - 0.8, top["tov_pct"].max() + 0.8)
ax.set_ylim(top["ast_pct"].min() - 4, top["ast_pct"].max() + 8)
texts, fixed = [], []
for _, r in top.iterrows():
    lk = r["player"] == SUBJECT
    if not (lk or (r["player"], r["season"]) in KEY_TA):
        continue
    st = dict(fontsize=17 if lk else 15, fontweight="semibold" if lk else "regular", color=ACCENT if lk else FG, zorder=4)
    n = NUDGE_TA.get((r["player"], r["season"]))
    if n:
        fixed.append(ax.annotate(r["label"], (r["tov_pct"], r["ast_pct"]), xytext=n, textcoords="offset points",
                                 arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.6), **st))
    else:
        texts.append(ax.text(r["tov_pct"], r["ast_pct"], r["label"], **st))
px, py = ring_points(top, "tov_pct", "ast_pct", hl, 0.15, 1.0)
adjust_text(texts, x=px, y=py, objects=fixed, ax=ax, expand=(1.3, 1.6), force_static=(0.4, 0.8), time_lim=3,
            arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.6))
zl = dict(transform=ax.transAxes, color=FG, alpha=0.55, fontsize=16, fontweight="semibold")
ax.text(0.01, 0.97, "CREATES + PROTECTS THE BALL", ha="left", va="top", **zl)
ax.text(0.99, 0.97, "HIGH-RISK CREATOR", ha="right", va="top", **zl)
ax.text(0.01, 0.03, "LOW-RISK SCORER", ha="left", va="bottom", **zl)
ax.text(0.99, 0.03, "TURNOVERS WITHOUT CREATING", ha="right", va="bottom", **zl)
style_axes(ax, "Turnover %  (turnovers per 100 plays)", "Assist %")
T.titles(fig, "Luka creates like almost no one. It costs turnovers.",
         "AST% vs TOV% · Top 30 usage seasons all-time · dashed lines = group averages", SRC_BR)
T.save(fig, "03_ast_vs_tov.png")


# ═════ 4. Teammates' TS% with vs without (WOWY) ═════
k = m.wowy(pd.read_csv(DATA / "teammates_ts_with_without_luka.csv"), min_minutes=100)
fig, ax = T.figure()
for y, r in k.iterrows():
    up = r["ts_diff"] > 0
    ax.plot([r["ts_without"] * 100, r["ts_with"] * 100], [y, y], color=ACCENT if up else MUTED, alpha=0.55, lw=4, zorder=1)
    ax.scatter(r["ts_without"] * 100, y, color=MUTED, s=240, zorder=2)
    ax.scatter(r["ts_with"] * 100, y, color=ACCENT, s=280, edgecolor=BG, linewidth=2, zorder=3)
    ax.text(max(r["ts_with"], r["ts_without"]) * 100 + 1.2, y, f"{r['ts_diff']:+.1f}", va="center",
            fontsize=18, fontweight="semibold", color=ACCENT if up else FG)
ax.set_yticks(range(len(k))); ax.set_yticklabels(k["player"])
lo = k[["ts_with", "ts_without"]].min().min() * 100; hi = k[["ts_with", "ts_without"]].max().max() * 100
ax.set_xlim(lo - 3, hi + 5); ax.set_ylim(-0.7, len(k) - 0.3)
style_axes(ax, "True shooting %")
ax.tick_params(axis="y", labelsize=18)
ax.grid(axis="x", color=FG, alpha=0.1)
for lx, c, t in [(0.70, MUTED, "without Luka"), (0.82, ACCENT, "with Luka")]:
    ax.scatter([lx], [0.818], s=220, color=c, transform=fig.transFigure, clip_on=False, zorder=5)
    fig.text(lx + 0.012, 0.818, t, color=FG, fontsize=16, va="center")
T.titles(fig, f"{(k['ts_diff'] > 0).sum()} of {len(k)} Lakers shoot better with Luka on the floor",
         "Teammate TS% with vs without Luka · min. 100 minutes in each split",
         "Data: pbpstats WOWY · 2026-27 through Nov 25")
T.save(fig, "04_teammates_wowy.png", dict(top=0.76, bottom=0.13, left=0.22, right=0.95))


# ═════ 5. Team net rating on/off ═════
oo = pd.read_csv(DATA / "lakers_on_off_luka.csv")
oo["net"] = m.net_rating(oo["ortg"], oo["drtg"])
swing = m.on_off_swing(*oo.set_index("split").loc[["on", "off"], "net"])
fig, ax = T.figure()
ys, cols, names = [1, 0], [ACCENT, MUTED], ["With Luka", "Without Luka"]
ax.barh(ys, oo["net"], color=cols, height=0.5)
ax.axvline(0, color=FG, alpha=0.5, linewidth=1.2)
for y, (_, r), c, nm in zip(ys, oo.iterrows(), cols, names):
    pos = r["net"] >= 0
    ax.text(r["net"] + (0.6 if pos else -0.6), y, f"{r['net']:+.1f}", ha="left" if pos else "right", va="center",
            fontsize=48, fontfamily=HEAD, fontweight="bold", color=ACCENT if c == ACCENT else FG)
    side = -0.6 if pos else 0.6
    ax.text(side, y + 0.08, nm, ha="right" if pos else "left", va="bottom", fontsize=22, fontweight="semibold", color=FG)
    ax.text(side, y - 0.06, f"Offense {r['ortg']:.1f}  ·  Defense {r['drtg']:.1f}", ha="right" if pos else "left",
            va="top", fontsize=16, color=FG, alpha=0.6)
lim = max(oo["net"].abs().max(), 10) + 8
ax.set_xlim(-lim, lim); ax.set_ylim(-0.7, 1.7); ax.set_yticks([])
style_axes(ax, "Net rating (points per 100 possessions)")
T.titles(fig, f"A {swing:.0f}-point swing when Luka sits", "Lakers net rating with vs without Luka on the floor",
         "Data: Basketball Reference on/off · 2026-27 through Nov 25")
T.save(fig, "05_lakers_on_off.png", dict(top=0.76, bottom=0.14, left=0.05, right=0.95))


# ═════ 6. MVP scorecard ═════
mvp = pd.read_csv(DATA / "mvp_candidates.csv").set_index("player").loc[
    ["Luka Dončić", "Shai Gilgeous-Alexander", "Victor Wembanyama"]]
mvp["win_pct"] = mvp["wins"] / (mvp["wins"] + mvp["losses"])
mvp["swing"] = m.on_off_swing(mvp["net_on"], mvp["net_off"])
rows = [("Team record", "win_pct", True, lambda r: f"{r.wins}-{r.losses}"),
        ("BPM (overall impact)", "bpm", True, "{:+.1f}"), ("Offense (OBPM)", "obpm", True, "{:+.1f}"),
        ("Defense (DBPM)", "dbpm", True, "{:+.1f}"), ("Efficiency (rTS%)", "rts", True, "{:+.1f}"),
        ("Turnover %", "tov_pct", False, "{:.1f}"), ("On/off swing", "swing", True, "{:+.1f}")]
fig, ax = T.figure()
ax.set_xlim(0, 4); ax.set_ylim(len(rows) + 0.6, -0.9); ax.axis("off")
cx = [1.75, 2.6, 3.45]
for x, n in zip(cx, ["LUKA", "SGA", "WEMBY"]):
    ax.text(x, -0.45, n, ha="center", va="center", fontsize=30, fontweight="semibold", color=FG)
for i, (label, col, higher, fmt) in enumerate(rows):
    y = i + 0.5
    if i % 2 == 0:
        ax.add_patch(plt.Rectangle((0.05, y - 0.5), 3.9, 1, color=SHADE, zorder=0))
    ax.text(0.15, y, label, ha="left", va="center", fontsize=19, color=FG)
    best = mvp[col].max() if higher else mvp[col].min()
    for x, (_, r) in zip(cx, mvp.iterrows()):
        txt = fmt(r) if callable(fmt) else fmt.format(r[col])
        lead = abs(r[col] - best) < 1e-9
        ax.text(x, y, txt, ha="center", va="center", fontsize=24 if lead else 21,
                fontweight="bold" if lead else "regular", color=ACCENT if lead else FG, alpha=1 if lead else 0.75)
T.titles(fig, "The MVP race, by the numbers", "Highlighted = category leader (ties share it)", SRC_BR)
T.save(fig, "06_mvp_scorecard.png", dict(top=0.77, bottom=0.07, left=0.04, right=0.96))


# ═════ 7. Luka's defense by season (DIFF%) ═════
dfn = pd.read_csv(DATA / "defense_luka_by_season.csv")
dfn["diff"] = m.diff_pct(dfn["dfg_pct"], dfn["normal_fg_pct"])
fig, ax = T.figure()
xs = range(len(dfn)); cols = [MUTED] * (len(dfn) - 1) + [ACCENT]
ax.bar(xs, dfn["diff"], color=cols, width=0.55)
ax.axhline(0, color=FG, alpha=0.5, linewidth=1.2)
for x, v, c in zip(xs, dfn["diff"], cols):
    ax.text(x, v + (0.35 if v >= 0 else -0.35), f"{v:+.1f}", ha="center", va="bottom" if v >= 0 else "top",
            fontsize=42, fontfamily=HEAD, fontweight="bold", color=ACCENT if c == ACCENT else FG)
ax.set_xlim(-0.6, len(dfn) - 0.4)
ax.set_xticks(list(xs)); ax.set_xticklabels([f"{s}\n{g} games" for s, g in zip(dfn["season"], dfn["gp"])])
ax.set_ylim(dfn["diff"].min() - 2.5, max(dfn["diff"].max(), 0) + 2.5)
style_axes(ax, None, "Opponent FG% minus their normal FG%")
ax.tick_params(axis="x", labelsize=18, pad=10)
ax.text(-0.45, dfn["diff"].min() + 1, "Below zero = shooters do worse than usual\n(better defense)",
        ha="left", va="center", color=FG, alpha=0.55, fontsize=16)
T.titles(fig, f"Shooters are {abs(dfn['diff'].iloc[-1]):.1f} points worse against Luka this season",
         "DIFF%: opponent FG% with Luka as closest defender, vs their usual FG%",
         "Data: NBA.com player tracking (defense dashboard)")
T.save(fig, "07_luka_defense_diff.png", dict(top=0.76, bottom=0.14, left=0.08, right=0.96))


# ═════ 8. Expectations: preseason win total vs pace ═════
wt = pd.read_csv(DATA / "win_totals.csv")
wt["pace"] = m.win_pace(wt["wins"], wt["losses"])
wt["above"] = m.wins_above_expectation(wt["wins"], wt["losses"], wt["preseason_win_total"])
fig, ax = T.figure()
ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis("off")
cx = {"proj": 5.6, "arrow": 8.1, "pace": 10.6, "diff": 14.6}
for x, lab in [(cx["proj"], "PRESEASON WIN TOTAL"), (cx["pace"], "CURRENT PACE"), (cx["diff"], "VS EXPECTED")]:
    ax.text(x, 7.6, lab, ha="center", fontsize=17, fontweight="semibold", color=FG, alpha=0.5)
for y, (_, r) in zip([5.4, 2.4], wt.iterrows()):
    c = ACCENT if r["team"] == "LAL" else FG
    ax.add_patch(plt.Rectangle((0.3, y - 1.25), 15.4, 2.5, color="#EDE7F2" if c == ACCENT else SHADE, zorder=0))
    ax.add_patch(plt.Rectangle((0.3, y - 1.25), 0.12, 2.5, color=c, zorder=1))
    ax.text(0.6, y, {"LAL": "LAKERS", "SAS": "SPURS"}[r["team"]], ha="left", va="center", fontsize=40,
            fontweight="bold", fontfamily=HEAD, color=FG)
    ax.text(cx["proj"], y + 0.15, f"{r['preseason_win_total']:g}", ha="center", va="center", fontsize=64,
            fontweight="bold", fontfamily=HEAD, color=FG, alpha=0.45)
    ax.annotate("", xy=(cx["arrow"] + 0.7, y + 0.15), xytext=(cx["arrow"] - 0.7, y + 0.15),
                arrowprops=dict(arrowstyle="-|>,head_width=0.5,head_length=0.8", color=FG, alpha=0.35, lw=3))
    ax.text(cx["pace"], y + 0.15, f"{r['pace']:.0f}", ha="center", va="center", fontsize=64, fontweight="bold",
            fontfamily=HEAD, color=c)
    ax.text(cx["pace"], y - 0.85, f"wins  ({r['wins']}-{r['losses']})", ha="center", fontsize=16, color=c)
    ax.text(cx["diff"], y + 0.1, f"{r['above']:+.0f}", ha="center", va="center", fontsize=80, fontweight="bold",
            fontfamily=HEAD, color=c)
T.titles(fig, "Nobody saw the Lakers coming", "Preseason sportsbook win total vs current 82-game pace",
         f"Data: preseason win totals · records as of {wt['as_of'].iloc[0]}")
T.save(fig, "08_win_totals_vs_pace.png", dict(top=0.79, bottom=0.08, left=0.04, right=0.96))
