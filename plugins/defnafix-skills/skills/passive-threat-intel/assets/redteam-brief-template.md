# Handover brief: attribution and infrastructure investigation, <campaign name>

**For:** red team / threat-intelligence analysts (human or AI agent).
**From:** <case owner>, <date>.
**Attachments:** `<technical report>`, `<YARA file>`, sealed samples on request (zip password `infected`).

---

## Your task

Build evidence that helps **law enforcement and the affected institutions** identify and disrupt the operators:
- map the infrastructure;
- find sibling samples and other target countries;
- link the kit to its builder or seller;
- assemble the victim-side money and phone trail.

You are **not** trying to identify a person yourselves, or to act against them. Your output is an evidence package for <police / national CERT / banks>.

## Rules of engagement (binding)

**Allowed.** Passive, third-party and public sources only:
- passive DNS, WHOIS/RDAP history, certificate transparency;
- historical scan datasets and sandboxes (read-only);
- public code search;
- observing public forums and channels;
- static analysis of sealed samples;
- hash lookups.

**Prohibited**, even though keys or credentials are known:
1. **No contact with operator systems.** Do not connect to, authenticate against, or send anything to the C2, panels, CI, telemetry or delivery sites. Do not replay recovered keys or configs.
2. **No active scanning, probing or exploitation** of operator infrastructure.
3. **No sending data into their telemetry.** No registering or sinkholing their expired domains unless the national CERT coordinates it.
4. **No contact with suspects, sellers or channels.** No purchases, social engineering or fake personas. Do not call, message or pay the scammers' numbers or QR codes.
5. **No face search** on photos in forged documents. **No targeting of people** who appear only in artefacts (certificate subjects, registry contacts, borrowed names).
6. **No public upload of samples** without the case owner's approval.
7. **Never put the victim's personal data** into any query or output, except the police package.
8. **Log every query** (source, query, UTC time, result hash or screenshot).

## What is already known

| Item | Value |
|---|---|
| Lure / delivery | <…> |
| Samples | <hashes, package names, certificate fingerprints> |
| C2 / telemetry | <hosts, IPs, ports, first seen> |
| Social-engineering channel | <numbers, accounts, personas, scripts> |
| Payment trail | <acquirer, merchant IDs, references> |
| Build and attribution traces | <CI paths, build clock, language, typos; with caveats> |
| Campaign | <published reporting it matches> |

## Work packages (in priority order)

1. **Victim-side trail** (needs consent; output goes to police only): messages, call logs, statements, transfer recipients.
2. **Infrastructure history:** passive DNS, co-hosted domains, IP sub-allocation, origin leaks in historical data, banner and certificate fingerprints, registration history.
3. **Lure network:** look-alike domains, loader artefacts, template phrases, sender-account patterns.
4. **Sibling samples and clustering:** YARA retrohunts, pivots on certificates, keys, flavours and DSNs; a C2 list per country; a timeline.
5. **Builder and seller:** packer or kit vendor, code-search hits, adverts (observe only).

## Deliverables

1. An evidence log (item, source, query, UTC time, hash or screenshot, analyst).
2. An updated indicator set (STIX 2.1 / MISP) with first and last seen dates.
3. A findings memo separating **facts**, **inferences** and **unknowns**, with Admiralty ratings, listing what only police or providers can obtain.
4. A takedown and notification list with the evidence for each item.

## Stop conditions

Report back to the case owner and stop if:
- a task would need touching operator systems;
- evidence points at a specific individual;
- other victims' data turns up.
