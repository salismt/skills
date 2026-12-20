# Indonesia: who holds what, and where to report

## Records only investigators can obtain (list them in the police summary)

| Holder | What to request |
|---|---|
| Mobile operator (prefix tells which: 0811-0813, 0821-0823, 0851-0853 Telkomsel; 0814-0816, 0855-0858 Indosat; 0817-0819, 0859, 0877-0878 XL; 0831-0833, 0838 Axis; 0895-0899 Tri; 0881-0889 Smartfren. Verify with the operator if it matters) | Subscriber identity (NIK/KK the SIM is registered to), call and SMS records, cell-tower locations for the incident window |
| Meta (WhatsApp) | Account registration date, devices, IP addresses, call metadata |
| Google (Gmail) | Account creation data, recovery phone and email, creation and login IPs, the send log for a Message-ID |
| QRIS acquirer or payment aggregator (from the QR's `ID.<ACQUIRER>.WWW` tag) and the merchant (for example Peruri for e-Meterai) | Merchant owner (KYC), and the account or session that generated a dynamic QR (reference number, terminal ID, time) |
| Victim's and recipient banks | Access logs, new devices and payees, the recipient (mule) account's KYC |
| Cloudflare | Account owner and origin IP for a proxied lure domain |
| Domain registrar | Registrant and payment data |
| Hosting / IP owner (look up with RDAP); resellers sit under blocks such as Cogent's | Customer of the VPS |
| The impersonated agency (DJP, a bank, …) | Verification of forged employee IDs, and whether the names belong to real staff |

## Parallel reporting channels (the victim or family can file these)

- **Bareskrim Polri – Direktorat Tindak Pidana Siber / patrolisiber.id:** the criminal report. Attach the summary and the evidence with hashes.
- **IASC OJK (Indonesia Anti-Scam Centre):** for financial scams. Banks and payment companies coordinate fast freezes, so file early.
- **aduannomor.id (Komdigi):** blocks scam phone numbers.
- **DJP:** pengaduan@pajak.go.id, Kring Pajak 1500200, pengaduan.pajak.go.id (misuse of the DJP name). DJP's only official email domain is @pajak.go.id.
- **The bank's 24-hour line:** block mobile banking and review devices and payees.
- **In WhatsApp:** Report and block. **Keep the chat.**
- **Leaks by an organisation:** report under the PDP law (UU 27/2022) once a likely source is identified.

## Legal hooks investigators commonly cite (their decision, not ours)

- **UU ITE:** illegal access; manipulating electronic information so it appears authentic; false information that harms consumers.
- **KUHP:** fraud (penipuan) and forgery (pemalsuan surat).
