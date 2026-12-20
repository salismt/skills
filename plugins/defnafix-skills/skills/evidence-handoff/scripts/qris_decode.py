"""Decode a QRIS (EMVCo merchant-presented) code from an image or a raw payload string.

usage: python3 -I qris_decode.py <image.jpg | payload-string>
Images are read with zbarimg (brew install zbar). Prints the tag tree with field names.
Read-only; it never pays or contacts anything.
"""
import os
import subprocess
import sys

TOP = {"00": "Payload format", "01": "Point of initiation (11=static, 12=dynamic one-time)",
       "52": "Merchant category code", "53": "Currency (360=IDR)", "54": "Amount",
       "55": "Tip indicator", "58": "Country", "59": "Merchant name", "60": "Merchant city",
       "61": "Postal code", "62": "Additional data", "63": "CRC"}
ACCT = {"00": "Globally unique ID (acquirer)", "01": "Merchant PAN", "02": "Merchant ID (acquirer)",
        "03": "Merchant criteria (UMI/UKE/UME/UBE)"}
ADD = {"01": "Bill number", "02": "Mobile number", "03": "Store label", "04": "Loyalty",
       "05": "Reference label", "06": "Customer label", "07": "Terminal label", "08": "Purpose",
       "09": "Additional consumer data"}


def tlv(s):
    i = 0
    while i + 4 <= len(s):
        tag, ln = s[i:i + 2], int(s[i + 2:i + 4])
        yield tag, s[i + 4:i + 4 + ln]
        i += 4 + ln


def main():
    arg = sys.argv[1]
    if os.path.isfile(arg):
        payload = subprocess.run(["zbarimg", "--raw", "-q", arg], capture_output=True, text=True).stdout.strip()
    else:
        payload = arg.strip()
    if not payload:
        raise SystemExit("no QR payload found")
    print("payload:", payload, "\n")
    for tag, val in tlv(payload):
        if "26" <= tag <= "51":
            print(f"{tag} Merchant account information")
            for st, sv in tlv(val):
                print(f"     {st} {ACCT.get(st, '?'):38} {sv}")
        elif tag == "62":
            print(f"{tag} {TOP[tag]}")
            for st, sv in tlv(val):
                print(f"     {st} {ADD.get(st, '?'):38} {sv}")
        else:
            print(f"{tag} {TOP.get(tag, '?'):45} {val}")


if __name__ == "__main__":
    main()
