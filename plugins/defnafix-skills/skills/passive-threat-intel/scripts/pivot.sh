#!/bin/sh
# Passive pivots for one or more domains: public DNS (dns.google), certificate transparency (crt.sh), RDAP.
# Contacts only third-party services, never the target. Needs network access to dns.google, crt.sh, rdap.org.
# usage: pivot.sh domain [domain ...]
set -u
echo "# pivot run $(date -u +%FT%TZ) (log this output for chain of custody)"
for d in "$@"; do
  echo; echo "################ $d"
  for t in A AAAA CNAME NS SOA; do
    printf '  %-5s ' "$t"
    curl -s --max-time 15 "https://dns.google/resolve?name=$d&type=$t" | python3 -I -c '
import sys, json
d = json.load(sys.stdin)
ans = [a["data"] for a in d.get("Answer", [])]
print(ans if ans else ("NXDOMAIN" if d.get("Status") == 3 else "-"))'
  done
  echo "  -- certificate transparency (crt.sh, %.$d)"
  curl -s --max-time 40 "https://crt.sh/?q=%25.$d&output=json" | python3 -I -c '
import sys, json
try:
    rows = json.load(sys.stdin)
except Exception:
    print("     (no data / crt.sh busy)"); sys.exit()
seen = {}
for r in rows:
    for n in r["name_value"].split("\n"):
        seen.setdefault(n, []).append((r["not_before"][:10], r["issuer_name"].split("O=")[-1].split(",")[0]))
for n, v in sorted(seen.items(), key=lambda kv: min(x[0] for x in kv[1])):
    print(f"     {n:38} first {min(x[0] for x in v)} last {max(x[0] for x in v)} certs {len(v):3} {v[0][1]}")'
  echo "  -- RDAP"
  curl -sL --max-time 20 "https://rdap.org/domain/$d" | python3 -I -c '
import sys, json
try:
    d = json.load(sys.stdin)
except Exception:
    print("     (no RDAP JSON for this TLD; use the registry WHOIS)"); sys.exit()
print("     events:", [(e["eventAction"], e["eventDate"][:10]) for e in d.get("events", [])])
print("     registrar:", [[x[3] for x in e.get("vcardArray", [None, []])[1] if x[0] == "fn"] for e in d.get("entities", []) if "registrar" in e.get("roles", [])])
print("     nameservers:", [n["ldhName"] for n in d.get("nameservers", [])])'
  for ip in $(curl -s --max-time 15 "https://dns.google/resolve?name=$d&type=A" | python3 -I -c 'import sys,json; print(" ".join(a["data"] for a in json.load(sys.stdin).get("Answer",[]) if a.get("type")==1))'); do
    printf '  -- IP %-16s ' "$ip"
    curl -sL --max-time 20 "https://rdap.org/ip/$ip" | python3 -I -c '
import sys, json
d = json.load(sys.stdin)
names = []
for e in d.get("entities", []):
    names += [x[3] for x in e.get("vcardArray", [None, []])[1] if x[0] in ("fn", "org")]
print(d.get("name"), "|", d.get("country"), "|", d.get("startAddress"), "-", d.get("endAddress"), "|", "; ".join(names[:3]), "(network owner, not the attacker)")'
  done
done
