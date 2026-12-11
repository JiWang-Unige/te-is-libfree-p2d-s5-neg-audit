#!/usr/bin/env python
"""§5 scale-up gate (PREREG v1 §5): does adding D-NEW-TRAIN help on D-NEW-DEV?
Model code is d0_run.py itself (exec'd in library mode: same features, two-stage LightGBM, hyper-parameters, strict labels).
Training sets (all D-P1 folds pooled; D-P1 pool as D0 S5: disputed == 0, ncall > 0):
  A      : D-P1 only
  B      : D-P1 + D-NEW-TRAIN (main_train == 1: no IS91, no discovery tier, no site_dup; ncall > 0)
  F<f>   : D-P1 + a random fraction f of D-NEW-TRAIN element clusters (f = 0.125, 0.25, 0.5), for the end-of-curve slope
Test: every D-NEW-DEV event (clusters disjoint from D-P1 and D-NEW-TRAIN by construction). Models: seqp (R-seq+, primary), tool.
Seeds 0-4 (stage-1 OOF halves; cluster subsample for F).
Usage:
  d5_run.py <d0dir> <d0featdir> <d5dir> <outdir> comb          # concat builds + feature matrices into <outdir>/comb
  D5_WORKERS=2 D5_THREADS=4 d5_run.py <d0dir> <d0featdir> <d5dir> <outdir> run
  d5_run.py <d0dir> <d0featdir> <d5dir> <outdir> eval
(d5 feature matrices first: d0_run.py <d5dir> <d5dir>/feat feats)
"""
import sys, os
import numpy as np, pandas as pd

D0, D0F, D5, OD, MODE = sys.argv[1:6]
HERE = os.path.dirname(os.path.abspath(__file__))
CB = f"{OD}/comb"
os.makedirs(f"{CB}/pred", exist_ok=True)

if MODE == "comb":
    e0 = pd.read_csv(f"{D0}/events.tsv", sep="\t"); e1 = pd.read_csv(f"{D5}/events.tsv", sep="\t")
    assert not set(e0.ev) & set(e1.ev), "ev id collision between D-P1 and D-NEW"
    e0["main_train"] = 1; e0["site_dup"] = 0
    e1["fold_v1"] = -1
    EV = pd.concat([e0, e1], ignore_index=True)
    EV["elem_cl_v1"] = EV.elem_cl_v1.astype(str)
    EV.to_csv(f"{CB}/events.tsv", sep="\t", index=False)
    for f in ("ends", "pairs"):
        a = pd.read_parquet(f"{D0}/{f}.parquet"); b = pd.read_parquet(f"{D5}/{f}.parquet")
        assert list(a.columns) == list(b.columns), f
        pd.concat([a, b], ignore_index=True).to_parquet(f"{CB}/{f}.parquet")
    for x in ("X_seq", "X_seqp"):
        a = np.load(f"{D0F}/{x}.npy"); b = np.load(f"{D5}/feat/{x}.npy")
        np.save(f"{CB}/{x}.npy", np.vstack([a, b]))
    print(EV.groupby(EV.source.where(EV.source.str.startswith("D-NEW"), "D-P1")).size())
    sys.exit()

if MODE == "run":
    sys.argv = [f"{HERE}/d0_run.py", CB, CB, "lib"]
    OD5 = OD
    exec(compile(open(f"{HERE}/d0_run.py").read(), "d0_run.py", "exec"))   # defines EV, E, P, run_model, ... (MODE 'lib' runs nothing)
    OD = OD5   # d0_run sets OD = comb dir
    import time
    src = EV.source.astype(str).values
    p1 = np.flatnonzero(~pd.Series(src).str.startswith("D-NEW").values & (EV.disputed.values == 0) & (EV.ncall.values > 0))
    nt = np.flatnonzero((src == "D-NEW-TRAIN") & (EV.main_train.values == 1) & (EV.ncall.values > 0))
    te = np.flatnonzero(src == "D-NEW-DEV")
    ntcl = np.array(sorted(set(EV.elem_cl_v1.values[nt])))
    jobs = [(m, c, s) for m in ("seqp", "tool") for c in ("A", "B", "F0.125", "F0.25", "F0.5") for s in range(5)]
    J = pd.DataFrame(jobs, columns=["model", "cfg", "seed"]); J["job"] = [f"{m}_{c}_s{s}" for m, c, s in jobs]
    J.to_csv(f"{OD}/jobs.tsv", sep="\t", index=False)

    def do5(r, threads):
        out = f"{OD}/pred_{r.job}.tsv"
        if os.path.exists(out): return
        t0 = time.time()
        if r.cfg == "A": tr = p1
        elif r.cfg == "B": tr = np.concatenate([p1, nt])
        else:
            f = float(r.cfg[1:]); rng = np.random.default_rng(r.seed * 1000 + int(f * 1000))
            pick = rng.choice(ntcl, size=max(1, round(f * len(ntcl))), replace=False)
            tr = np.concatenate([p1, nt[np.isin(EV.elem_cl_v1.values[nt], pick)]])
        tep, sc = run_model(r.model, tr, te, "strict", r.seed, threads)
        df = pd.DataFrame(dict(evc=Pev[tep], sc=sc, d=P.maxd_strict.values[tep], dl=P.maxd_len.values[tep], s=P.s.values[tep], e=P.e.values[tep]))
        best = df.loc[df.groupby("evc").sc.idxmax()].set_index("evc")
        res = pd.DataFrame(dict(ev=EV.ev.values[te]), index=te)
        d = best.d.reindex(te); dl = best.dl.reindex(te)
        for k in (0, 2, 5):
            res[f"c{k}"] = (d <= k).astype(int); res[f"cL{k}"] = (dl <= k).astype(int)
        ap = rows_of(te, Pev); od = pd.Series(P.maxd_strict.values[ap]).groupby(Pev[ap]).min()
        g = ap[P.g0.values[ap] == 1]; og = pd.Series(P.maxd_strict.values[g]).groupby(Pev[g]).min()
        res["orcD2"] = (od.reindex(te) <= 2).astype(int); res["orcG2"] = (og.reindex(te) <= 2).astype(int)
        res["s"] = best.s.reindex(te).fillna(-1).astype(int); res["e"] = best.e.reindex(te).fillna(-1).astype(int)
        res["ntrain"] = len(tr); res["ktrain"] = len(set(EV.elem_cl_v1.values[tr])); res["nnew"] = len(tr) - len(p1)
        res["sec"] = round(time.time() - t0, 1)
        res.to_csv(out + ".tmp", sep="\t", index=False); os.replace(out + ".tmp", out)

    nw, th = int(os.environ.get("D5_WORKERS", "2")), int(os.environ.get("D5_THREADS", "4"))   # sys.argv was replaced for the exec
    todo = [r for r in J.itertuples() if not os.path.exists(f"{OD}/pred_{r.job}.tsv")]
    if os.environ.get("D5_ONLY"): todo = [r for r in todo if r.job in os.environ["D5_ONLY"].split(",")]
    print(len(todo), "jobs; D-P1 train", len(p1), "D-NEW-TRAIN", len(nt), "clusters", len(ntcl), "DEV", len(te), flush=True)
    from multiprocessing import get_context
    def _w(i):
        try:
            do5(todo[i], th)
        except Exception as ex:
            print("FAIL", todo[i].job, repr(ex), flush=True); return
        print(todo[i].job, flush=True)
    with get_context("fork").Pool(nw) as pool:
        for _ in pool.imap_unordered(_w, range(len(todo))): pass
    print("D5_DONE", flush=True)
    sys.exit()

if MODE == "eval":
    EV = pd.read_csv(f"{CB}/events.tsv", sep="\t", dtype={"elem_cl_v1": str})
    J = pd.read_csv(f"{OD}/jobs.tsv", sep="\t")
    A = pd.concat([pd.read_csv(f"{OD}/pred_{r.job}.tsv", sep="\t").assign(model=r.model, cfg=r.cfg, seed=r.seed) for r in J.itertuples()
                   if os.path.exists(f"{OD}/pred_{r.job}.tsv")])
    A = A.merge(EV[["ev", "elem_cl_v1", "resL", "resR", "site_dup", "family", "species"]], on="ev")
    meta = A.groupby(["model", "cfg"]).agg(nseed=("seed", "nunique"), ntrain=("ntrain", "mean"), ktrain=("ktrain", "mean"), nnew=("nnew", "mean"), sec=("sec", "mean"))
    meta.to_csv(f"{OD}/meta.tsv", sep="\t")
    NB = 10000; rng = np.random.default_rng(20261210)
    out, gates = [], []
    for setname, filt in (("primary", lambda d: (d.resL != "unresolved") & (d.resR != "unresolved")),
                          ("primary_indep", lambda d: (d.resL != "unresolved") & (d.resR != "unresolved") & (d.site_dup == 0)),
                          ("all_dev", lambda d: d.ev == d.ev)):
        S = A[filt(A)]
        M = S.groupby(["model", "cfg", "ev", "elem_cl_v1"])[["c0", "c2", "c5", "cL2", "orcD2", "orcG2"]].mean().reset_index()
        cl = np.array(sorted(M.elem_cl_v1.unique())); ci = {c: i for i, c in enumerate(cl)}
        B = rng.integers(0, len(cl), size=(NB, len(cl)))
        W = np.zeros((NB, len(cl))); np.add.at(W, (np.repeat(np.arange(NB), len(cl)), B.ravel()), 1)   # cluster multiplicities
        def boot(v):   # v: per-event values (DataFrame with ev, elem_cl_v1, val) -> point, boot array
            g = v.groupby("elem_cl_v1").val.agg(["sum", "size"]).reindex(cl).fillna(0)
            return g["sum"].sum() / g["size"].sum(), (W @ g["sum"].values) / (W @ g["size"].values)
        vals = {}
        for (m, c), g in M.groupby(["model", "cfg"]):
            for metric in ("c2", "c0", "c5", "cL2", "orcD2", "orcG2"):
                pt, bs = boot(g.rename(columns={metric: "val"}))
                if metric == "c2": vals[(m, c)] = g.set_index("ev")[["elem_cl_v1", "c2"]]
                out.append(dict(set=setname, model=m, cfg=c, metric=metric, n=len(g), clusters=g.elem_cl_v1.nunique(),
                                value=pt, lo=np.quantile(bs, .025), hi=np.quantile(bs, .975)))
        def diff(a, b, label):
            x = vals[a].join(vals[b].c2.rename("c2b"), how="inner"); x["val"] = x.c2b - x.c2
            pt, bs = boot(x.reset_index())
            gates.append(dict(set=setname, contrast=label, n=len(x), diff_pp=100 * pt, lo_pp=100 * np.quantile(bs, .025),
                              hi_pp=100 * np.quantile(bs, .975), p_le0=(bs <= 0).mean()))
        for m in ("seqp", "tool"):
            if (m, "A") in vals and (m, "B") in vals:
                diff((m, "A"), (m, "B"), f"{m}: B - A (add D-NEW-TRAIN)")
            if (m, "F0.5") in vals and (m, "B") in vals:
                diff((m, "F0.5"), (m, "B"), f"{m}: B - F0.5 (last doubling of new clusters)")
            if (m, "F0.25") in vals and (m, "F0.5") in vals:
                diff((m, "F0.25"), (m, "F0.5"), f"{m}: F0.5 - F0.25")
        if ("tool", "B") in vals and ("seqp", "B") in vals:
            diff(("tool", "B"), ("seqp", "B"), "B: seqp - tool")
    pd.DataFrame(out).to_csv(f"{OD}/summary.tsv", sep="\t", index=False)
    G = pd.DataFrame(gates); G.to_csv(f"{OD}/gates.tsv", sep="\t", index=False)
    pd.set_option("display.width", 200)
    print(meta.to_string()); print(G.to_string())
    print(pd.DataFrame(out).query("metric == 'c2'").to_string())
