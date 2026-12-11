# An accounting web app for a trading business with events, cash advances and inventory

(Entities generalised: "event" = exhibition/pop-up/market; "advance" = custody/petty cash.)

## Screens that earned their place
- **Dashboard alerts:** open advances, expenses without a document, unsettled items.
- **Expenses hub:** a card per section (general, each event, factory/workshop, advances, payroll, profit distribution). Totals appear only after opening a section. The "all expenses" view is a UNION of the section tables with a section key (`general`, `ev:<id>`, `factory`, `cu:<id>`, `profit`).
- **Events:** contract/rent, sales (cash / card-network / transfer split + receipt photos, mandatory), staff shares (salary or days×daily wage+bonus, paid so far), expenses, goods taken from the warehouse (cost flows into the event), net profit. Event type (temporary / monthly / permanent) drives the report layout: monthly = rent spread by days; staged = one stage per contract.
- **Cash advances:** a page per holder with balance, expenses (subcategory, optional target event), bulk assignment, handover entries (excluded from event cost queries).
- **Bank ledger:** per account views by person / entity / category with a justification and status per line; compare advances against the statement.
- **Inventory:** live warehouse (staff link), stocktake via catalog (supervisor + storekeeper links), cost per item, PDF report with signatures.
- **P&L, activity log, recurring expenses, backups, accountant portal, tax-invoice scanner.**

## Financial rules (each one cost a day once)
1. Expense = the bank statement; chats, receipts, advances are detail linked to a parent (see `bookkeeping-principles.md`).
2. Consignment sales of a third party (e.g. a partner selling their own goods at your event): show for information; don't deduct from cash/network/transfer, gross sales or net/target. Their share (e.g. 80%) is *theirs*, not profit — subtract it from any profit report; your commission is the remainder.
3. Cost of goods isn't a line in the sales total: enter it as an event expense "other" (goods + shipping + customs) or compute it from items × quantity.
4. Inventory cost = supplier price × landed-cost factor; mixed shipments use a **weighted average per kg** (not simple average).
5. Advance expenses follow the advance's event automatically, overridable per receipt; a blank override falls back to the advance's event.
6. An advance given to X *inside* another advance plus X's own advance linked to the same event is a classic **double count**; likewise a target (bonus) paid from an advance and again inside payroll. Check both before reporting a net.
7. Summary tables must assert that rows add up to the total (a sub-total once showed 16,012 instead of 41,762).
8. Owner's current account vs company: decide once whether transfers between the owner's and the company's accounts are internal moves; private spending is separated, not treated as unrecorded withdrawals.

## Reconciliation pipeline
1. Sources ready? receipts in the app, chat-group export (zip with media), bank statements.
2. Archive the chat (extract → index to Excel + attachment JSON); keep a master map of receipts by hash.
3. Scan new receipts only (never "re-read all" without a reason). Local reader first; small vision model for failures; mid model for matching; strongest only for hard financial cases.
4. Read bank-statement PDFs (RTL Arabic text arrives reversed/garbled: split at symbols and reverse word order; trust the categorised statement text), match transfers to site expenses.
5. Match rules: try amount − local fee variants (e.g. 1.15 / 0.58 / 0.57 / 0.5 / 5.75 for large transfers); window ±3 days (statement) and ±5 days (site); refunded deposits aren't expenses; rent is a contract field, not a row; a transfer can be split across two rows (salary + fee).
6. Before entering anything, search **every** section (general, every event, factory, advances, payroll) — automated matchers miss split amounts.
7. Enter only after the owner approves the list, each in its own section with its receipt.
8. Deliver a table (n of N matched/entered/open) + the owner's decisions only.

## Tax and invoices
Classify purchase invoices as taxable / non-taxable / blurry / unreadable; QR first (`einvoice-ksa.md`), OCR second; an accountant account with period approval; the accountant portal shows purchases only (output VAT comes from the sales system). Alert advance holders to keep the invoice.
