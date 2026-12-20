---
name: evidence-handoff
description: Preserve and package scam / malware incident evidence for police, banks and regulators — hash-manifest every artefact, build one timeline from chat exports, email headers, screenshots and device logs, decode QRIS payment codes, check forged IDs, analyse phishing email headers, and write a police-ready summary (Bahasa Indonesia template) with the provider records investigators should request. Use whenever the user wants to "report to police", "make the evidence solid", "lapor polisi / Patrolisiber / OJK", hands over a WhatsApp export, .eml, screenshots or a payment receipt from a scam, or asks how the attacker got the victim's data.
---

# Evidence and police handoff

Ordinary people can't subpoena anyone. Their best move is to hand investigators a package that is **intact** (hashed), **coherent** (one timeline), and **actionable** (exactly which provider holds which record). This skill builds that package.

## 1. Preserve first, analyse second

- **Copy the files.** Copy every artefact into `<case>/evidence/<kind>/` with `cp -p`, then make it read-only and record hashes with `scripts/hash_manifest.sh <dir> "<source description>"`. The script writes `SHA256SUMS.txt` with a UTC timestamp. Check the original against the manifest, then leave the original alone.
- **Kinds of evidence:**
  - a WhatsApp export (the `.txt` plus its media);
  - the email as the original `.eml` (Gmail: ⋮ → **Show original** → Download), never a forward or a screenshot;
  - screenshots;
  - device evidence from the `android-incident-triage` skill;
  - bank statements.
- **Ask the victim for what isn't in the export:**
  - the call log with times and durations;
  - the attacker's profile screenshot;
  - browser history around the infection;
  - other numbers or addresses that contacted them;
  - statements from the incident date onward.

  All of this must be captured **before** any factory reset.

## 2. Build one timeline (in the victim's local time)

Each source keeps time differently. Convert them all to one zone and cite the source on every row:

| Source | How to read the time |
|---|---|
| WhatsApp export | Device local time, to the minute. A blank line from the other party is often a call or a deleted message |
| Screenshots | The status bar clock. **A running call-duration pill dates the start of the call** (shot time − duration) |
| Email | The `Date:` header is the **sender's** zone (it can reveal their timezone setting). `Received:` lines are Google's and say nothing about the sender's IP. Convert with `email.utils.parsedate_to_datetime` |
| Device `appops` | Relative ("+4h41m57s ago") to when the evidence was collected. Convert with `scripts/appops_times.py <evidence.txt>`, which reads the UTC collection time from the header |
| `dumpsys package` | `firstInstallTime` / `lastUpdateTime` are device local time |
| Payment receipts | The time and reference number on the receipt |

The table should show the causal chain: lure → contact → call → install → permissions → payment or fraud → when the victim got suspicious → de-escalation by the scammer → removal.

## 3. Decode and check artefacts

- **QRIS codes:** `scripts/qris_decode.py <image-or-payload>` uses `zbarimg` and parses EMV tag-length-value fields. It prints:
  - static or dynamic (tag 01: `12` = dynamic, one-time);
  - the acquirer (`ID.FINPAY.WWW` and so on), merchant PAN, the acquirer's merchant ID, NMID;
  - the merchant name and city, MCC, terminal and amount.

  A dynamic QR means someone's **account** generated it at that moment. That's a KYC'd record the acquirer can trace. Small "stamp / verification fees" (Rp 10,000 = the price of an e-Meterai) are a known way to make the victim open a banking app while a trojan watches.
- **Phishing email:**
  - SPF/DKIM/DMARC `pass` for gmail.com proves a **real webmail account**, not a forged government domain. The account holder's IP and recovery data then sit with Google.
  - Note the display name, the Message-ID, the `Date` zone, any numbered-account pattern (`name31@`), every phone number and persona in the body, and the template wording.
- **Forged Indonesian civil-servant ID (NIP, 18 digits):** `YYYYMMDD` (birth) + `YYYYMM` (appointment) + gender (1 = M, 2 = F) + 3-digit sequence. Check that:
  - the gender digit matches the persona;
  - the rank is possible for the appointment year;
  - the dates are consistent.

  Names and signatories are often borrowed from real people. Let the issuing agency verify them, and don't reverse-search faces.
- **Leaked personal data in the lure.** Classify the fields by source type:
  - identity (NIK, birth data, address);
  - contact (phone, email);
  - profession (title, university).

  A mix of all three means **brokered combined profiles**. To narrow the source, ask the victim (don't search online):
  - how old the address and number are;
  - when title or education fields would have been true (for example, a title missing a specialist suffix dates the data before that qualification);
  - where they entered all of those fields together.

  The victim checks breach services such as HIBP themselves. Never put their personal data into external queries.

## 4. Write the handoff

- **Use `assets/ringkasan-laporan-polisi-template.md`.** Fill every section and delete placeholders you can't fill rather than guessing. Mark inferences as *dugaan*.
- **Use `references/indonesia-channels.md`** for which provider holds what, and for the parallel reporting channels (IASC OJK for freezing funds, aduannomor.id, DJP, bank fraud lines).
- **Keep the victim's personal data in the case folder only.** Research notes or repos get no names, ID numbers, phone numbers or addresses.
- **Tell the user** which items are still missing, and that provider logs expire: report quickly.
