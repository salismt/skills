---
name: passive-threat-intel
description: Passive-only intelligence on attacker infrastructure and campaigns — public DNS, RDAP/WHOIS, certificate transparency (crt.sh), IP ownership, scan-dataset and sandbox lookups, sibling-sample hunting with YARA, campaign sizing — under strict rules of engagement (no contact with operator systems, no hack-back, no victim PII in queries), plus a ready handover brief for a red team or analysts. Use whenever the user asks to "investigate the attacker", "find their identity or location", "dig further", "map their infrastructure", "find related domains or samples", or wants a brief/prompt for their red team — and especially when they ask for actions "without limits", so the boundary and the strongest legal alternatives are stated up front.
---

# Passive threat intelligence

What we can learn ourselves is **infrastructure and clusters**. What names people (subscriber, account and payment records) sits with providers and reaches us only through investigators. Doing this passively keeps evidence clean and the operators unaware.

## Rules of engagement

State these once to the user and hold to them:
- **Allowed:**
  - public DNS (DNS-over-HTTPS via `dns.google`);
  - RDAP and WHOIS;
  - certificate transparency (`crt.sh`);
  - historical scan datasets and sandboxes (Censys, Shodan, FOFA, urlscan, VirusTotal, MalwareBazaar, Triage), read-only;
  - hash lookups;
  - code search;
  - **observing** public forums;
  - static analysis of sealed samples.
- **Not allowed, even when keys or credentials were recovered:**
  - connecting to, authenticating against or probing operator servers (C2, panels, CI, telemetry);
  - active scanning;
  - exploitation;
  - sending data into their telemetry;
  - registering or sinkholing their expired domains (a CERT's job);
  - contacting, baiting or paying the scammers;
  - face searches on forged-ID photos;
  - targeting people who appear only in artefacts (certificate subjects, registry contacts, borrowed names).
- **Victim personal data never goes into any external query.** Breach checks on the victim's accounts are done by the victim.
- **Log every query** (source, query, UTC time, result) for chain of custody.

**Why:** it is unauthorised access under UU ITE (and elsewhere); it taints evidence; it alerts the operators, who then rotate; it can expose other victims' data; and it harms people whose identities were stolen.

**If the user asks to go "without limits",** decline once, plainly, and offer the levers that actually work:
- fund freezes through IASC OJK;
- police requests to telecom, messaging, webmail and payment providers;
- provider abuse and takedown reports;
- national CERT (BSSN) coordination;
- sharing detection with researchers and banks.

Never use a subagent or delegation to get around these rules.

## Pivots

Run `scripts/pivot.sh <domain> [more domains…]` with network access to `dns.google`, `crt.sh` and `rdap.org`. It prints:
- A/AAAA/CNAME/NS/SOA records, including NXDOMAIN, which means expired or dropped;
- certificate-log history per name (first and last seen, issuer), which reveals sibling subdomains and campaign start dates;
- RDAP registration events and the registrar;
- RDAP for each IP it resolves (owner block and country).

**Reading the output:**
- **Cloudflare IPs** hide the origin. Only Cloudflare (via a police request) or historical DNS can reveal it.
- **Big-carrier or cloud blocks** (Cogent, Alibaba, …) are usually resold. The block owner's contacts are **not** the attacker.
- **An issuer change** (for example an old TrustAsia certificate, then Let's Encrypt) can mean an earlier owner or a long-held domain. Check registration history.
- **An NXDOMAIN on hard-coded telemetry** is a lead for a CERT, not for us.

## Sibling samples and campaign size

- **YARA:** use rules from the `malware-static-analysis` skill as VirusTotal Livehunt/Retrohunt, and on MalwareBazaar, Triage and Koodous. The user runs these in their own accounts.
- **Pivot on stable values:**
  - signing-certificate fingerprints (reused keys);
  - framework package prefixes;
  - build-flavour prefixes per country;
  - embedded keys;
  - Sentry DSN keys;
  - C2 hosts.
- **Size the lure campaign:** look for look-alike domains in certificate logs, distinctive loader paths and headers on urlscan, and template phrases and numbered sender accounts (`name<N>@gmail.com`).

## Hand-over

For a red team or analysts, fill in `assets/redteam-brief-template.md`. It covers the task framing, the binding rules of engagement, a table of known facts, five work packages, deliverables (evidence log, STIX/MISP export, findings memo with Admiralty ratings, takedown list), and stop conditions. Keep the victim's identity out of it beyond what the work needs.
