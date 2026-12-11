#!/usr/bin/env python
"""§5 completeness checks (stage-audit S5 R1, ChatGPT M4). Fails (exit 1) unless: all 50 jobs present; each pred file has
exactly the D-NEW-DEV event set, no duplicates; DEV clusters disjoint from every training cluster; arm counts match meta.
Usage: d5_check.py <outdir_of_d5_run>"""
import sys, glob, os
import pandas as pd
OD = sys.argv[1]
E = pd.read_csv(f"{OD}/comb/events.tsv", sep="\t", dtype={"elem_cl_v1": str})
J = pd.read_csv(f"{OD}/jobs.tsv", sep="\t")
src = E.source.astype(str)
dev = set(E.ev[src == "D-NEW-DEV"])
p1 = (~src.str.startswith("D-NEW")) & (E.disputed == 0) & (E.ncall > 0)
nt = (src == "D-NEW-TRAIN") & (E.main_train == 1) & (E.ncall > 0)
bad = []
exp = {(m, c, k) for m in ("seqp", "tool") for c in ("A", "B", "F0.125", "F0.25", "F0.5") for k in range(5)}
if set(zip(J.model, J.cfg, J.seed)) != exp or len(J) != 50: bad.append("job grid != expected 2x5x5")
if E.ev.duplicated().any(): bad.append("duplicate event ids in comb/events.tsv")
meta = pd.read_csv(f"{OD}/meta.tsv", sep="\t").set_index(["model", "cfg"])
for m in ("seqp", "tool"):
    if int(meta.loc[(m, "A"), "ntrain"]) != int(p1.sum()) or int(meta.loc[(m, "A"), "ktrain"]) != E.elem_cl_v1[p1].nunique(): bad.append(f"meta A {m}")
    if int(meta.loc[(m, "B"), "ntrain"]) != int((p1 | nt).sum()) or int(meta.loc[(m, "B"), "ktrain"]) != E.elem_cl_v1[p1 | nt].nunique(): bad.append(f"meta B {m}")
for r in J.itertuples():
    f = f"{OD}/pred_{r.job}.tsv"
    if not os.path.exists(f): bad.append(f"missing {r.job}"); continue
    p = pd.read_csv(f, sep="\t")
    if p.ev.duplicated().any(): bad.append(f"dup {r.job}")
    if set(p.ev) != dev: bad.append(f"evset {r.job}")
dcl = set(E.elem_cl_v1[src == "D-NEW-DEV"]); tcl = set(E.elem_cl_v1[p1 | nt])
if dcl & tcl: bad.append(f"DEV/train cluster overlap {len(dcl & tcl)}")
if dcl & set(E.elem_cl_v1[src != "D-NEW-DEV"]): bad.append("DEV cluster shared with any non-DEV event")
print(f"jobs {len(J)}; DEV events {len(dev)} clusters {len(dcl)}; A train {int(p1.sum())} ev / {E.elem_cl_v1[p1].nunique()} cl; "
      f"B extra {int(nt.sum())} ev / {E.elem_cl_v1[nt].nunique()} cl; problems: {bad or 'none'}")
sys.exit(1 if bad else 0)
