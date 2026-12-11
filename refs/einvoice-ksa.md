# Saudi e-invoice QR (ZATCA) and invoice handling for small shops

## Decode a QR
`scripts/zatca_qr.py "<base64>"` decodes the simplified-invoice QR (TLV): 1 seller name · 2 VAT number · 3 timestamp · 4 total incl. VAT · 5 VAT amount. It also sanity-checks VAT/(total−VAT) ≈ 0.15. Read the QR image with OpenCV's `QRCodeDetector` (or pyzbar) first; free, local, no API.

## Why it matters
- A readable QR gives seller, VAT number, date and totals **without OCR** — far more reliable than OCR on blurry Arabic receipts.
- Use it to validate scanned purchase invoices: VAT number present and well-formed (15 digits), VAT ≈ 15% of net, date inside the filing period, invoice issued in the entity's name.

## Receipt scanning lessons
- Generic Tesseract is weak on Arabic receipts and Arabic-Indic digits: prefer a purpose-built reader and treat a missing OCR amount as "unread", not "wrong".
- Blurry photos: reject at upload with a clear message rather than saving unusable evidence; crop the receipt from the background and enlarge before re-reading.
- Classify by description keywords in a fixed order (e.g. fuel before meals; utilities only by invoice words), keep an "other" bucket under control, and review the "other" share regularly — a large "other" means the rules need work.
- Keep records for the statutory period (6 years for e-invoicing) and back them up.

(Not legal advice; confirm requirements with a licensed accountant.)
