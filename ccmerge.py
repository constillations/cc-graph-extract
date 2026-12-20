"""Merge 10 Common Crawl domain-graph releases (2024-06..2026-11) per target domain (2026-12-20).
refd_u = unique linking domains across all releases (targets <=3000 linkers), refd_max = max per-release count, n_rel = releases seen,
lq_u = link quality: sum over unique linkers of max(0, 8 - log10(harmonic rank)), n_good = linkers ranked top 1M. Out: merged.csv"""
import glob, gzip, numpy as np, pandas as pd
from collections import defaultdict
rev = lambda r: ".".join(r.split(".")[::-1])
L = defaultdict(set); RM = defaultdict(int); NR = defaultdict(int); HC = {}
for d in sorted(glob.glob("art/cc-main-*/")):
    for line in gzip.open(d + "refd.tsv.gz", "rt"):
        t, n = line.rstrip("\n").split("\t"); n = int(n); t = rev(t)
        RM[t] = max(RM[t], n); NR[t] += 1
    for line in gzip.open(d + "links.tsv.gz", "rt"):
        t, s = line.rstrip("\n").split("\t"); L[rev(t)].add(rev(s))
    for line in gzip.open(d + "ranks.tsv.gz", "rt"):
        p = line.rstrip("\n").split("\t")
        try: HC[rev(p[4])] = min(HC.get(rev(p[4]), 9e9), float(p[0]))
        except Exception: pass
rows = []
for t in RM:
    ls = L.get(t, set()); hr = [HC.get(s) for s in ls]
    rows.append(dict(domain=t, refd_u=len(ls) if ls or RM[t] <= 3000 else np.nan, refd_max=RM[t], n_rel=NR[t],
                     lq_u=sum(max(0, 8 - np.log10(h)) for h in hr if h), n_good=sum(1 for h in hr if h and h < 1e6),
                     hc_self=HC.get(t)))
M = pd.DataFrame(rows); M.to_csv("merged.csv", index=False)
print("targets", len(M), "median n_rel", M.n_rel.median(), "refd_u>refd_max share", (M.refd_u > M.refd_max).mean().round(2))
