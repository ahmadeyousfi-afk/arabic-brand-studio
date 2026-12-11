"""zatca_qr.py — decode the Base64 TLV payload of a Saudi (ZATCA) simplified e-invoice QR code.
Usage: python zatca_qr.py "<base64 string from the QR>"
Tags: 1 seller name, 2 VAT registration no., 3 timestamp, 4 invoice total (incl. VAT), 5 VAT amount.
Get the string from any QR reader (e.g. OpenCV QRCodeDetector, pyzbar). Pure standard library."""
import base64, sys
TAGS = {1: "seller", 2: "vat_number", 3: "timestamp", 4: "total_with_vat", 5: "vat_amount"}
def decode(b64):
    raw = base64.b64decode(b64 + "=" * (-len(b64) % 4)); i = 0; out = {}
    while i + 2 <= len(raw):
        tag, n = raw[i], raw[i + 1]; val = raw[i + 2:i + 2 + n]; i += 2 + n
        out[TAGS.get(tag, f"tag{tag}")] = val.decode("utf-8", "replace") if tag < 6 else val.hex()
    return out
if __name__ == "__main__":
    d = decode(sys.argv[1])
    for k, v in d.items(): print(f"{k}: {v}")
    try:
        t, v = float(d["total_with_vat"]), float(d["vat_amount"])
        print(f"check: VAT/(total-VAT) = {v / (t - v):.4f}  (~0.15 for standard-rated)")
    except Exception: pass
