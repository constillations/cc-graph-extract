# Wayback CDX per domain: first capture year + months with captures. Polite: 1 request at a time, backoff on 429.
import json, sys, time, urllib.request, urllib.parse
out = open("wayback.csv", "w"); out.write("domain,wb_first,wb_months\n")
D = open("wb_domains.txt").read().split(); i, n = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 1)
for d in D[i::n]:
    q = urllib.parse.urlencode(dict(url=d, output="json", fl="timestamp", collapse="timestamp:6", limit=3000))
    for wait in [0, 10, 30, 60, 120]:
        time.sleep(wait)
        try:
            j = json.load(urllib.request.urlopen(urllib.request.Request("https://web.archive.org/cdx/search/cdx?" + q, headers={"User-Agent": "research-script/1.0"}), timeout=60))
            ts = [x[0] for x in j[1:]]
            out.write(f"{d},{ts[0][:4] if ts else str()},{len(ts)}\n"); out.flush(); break
        except Exception as e:
            print(d, "retry", e, file=sys.stderr)
    time.sleep(1.5)
print("done", file=sys.stderr)
