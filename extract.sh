#!/bin/bash
# Filter one Common Crawl domain-level hyperlink graph release to our target domains (public data, CC terms of use).
set -euo pipefail
R=${1:-cc-main-2026-sep-oct-nov}
B=https://data.commoncrawl.org/projects/hyperlinkgraph/$R/domain/$R-domain
get() { curl -sSfL --retry 10 --retry-delay 30 "$B-$1.txt.gz"; }
mkdir -p out; T0=$(date +%s)
# 1. ids of target domains (vertices: id, reversed domain, n_hosts)
get vertices | pigz -dc | mawk -F'\t' 'NR==FNR{t[$1]=1;next} ($2 in t){print $1"\t"$2}' <(pigz -dc targets.txt.gz) - > tid.tsv
echo "targets found: $(wc -l < tid.tsv) in $(( $(date +%s)-T0 ))s"
# 2. edges (from, to) into targets
get edges | pigz -dc | mawk -F'\t' 'NR==FNR{t[$1]=1;next} ($2 in t)' tid.tsv - > e.tsv
echo "edges into targets: $(wc -l < e.tsv) in $(( $(date +%s)-T0 ))s"
# 3. refd per target (all), edges kept for targets with <= 3000 linkers
mawk -F'\t' '{c[$2]++} END{for(k in c) print k"\t"c[k]}' e.tsv > cnt.tsv
mawk -F'\t' 'NR==FNR{if($2<=3000) s[$1]=1; next} ($2 in s)' cnt.tsv e.tsv > es.tsv
cut -f1 es.tsv | sort -u > lid.txt
# 4. names for targets + kept linkers
cat <(cut -f1 tid.tsv) lid.txt | sort -u > need.txt
get vertices | pigz -dc | mawk -F'\t' 'NR==FNR{n[$1]=1;next} ($1 in n){print $1"\t"$2}' need.txt - > names.tsv
# 5. ranks (harmonic centrality, pagerank) for those names
cut -f2 names.tsv > need_names.txt
get ranks | pigz -dc | mawk -F'\t' 'NR==FNR{n[$1]=1;next} ($5 in n)' need_names.txt - > ranks.tsv
mawk -F'\t' 'NR==FNR{nm[$1]=$2;next} {print nm[$1]"\t"$2}' names.tsv cnt.tsv | pigz > out/refd.tsv.gz
mawk -F'\t' 'NR==FNR{nm[$1]=$2;next} {print nm[$2]"\t"nm[$1]}' names.tsv es.tsv | pigz > out/links.tsv.gz
pigz -c ranks.tsv > out/ranks.tsv.gz
echo "$R done in $(( $(date +%s)-T0 ))s"; ls -la out
