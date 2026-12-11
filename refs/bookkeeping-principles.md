# Bookkeeping principles for small businesses (reconciling receipts, chat exports, bank statements)

Rules distilled from many painful reconciliations. They hold for any small business using a bank statement, chat-group receipts and a cash-advance ("custody") system.

## Golden rules
1. **Expense = the bank statement only.** Chat messages, receipts, advances and card slips are *detail* linked to a parent statement line — they never add a second expense.
2. **A transfer to a person or a card is counted once at its total**, then broken down inside and linked to the parent without counting again. Cash from events works the same way.
3. **One rent is recorded once**: either the rent amount or its payments, not both. Check payments already booked as general expense before raising the rent amount.
4. **Don't delete a "duplicate" before verifying custody**: one was really a 500 hand-over to an employee.
5. **Check which card/account before setting a source in bulk** — a card number can belong to a different person or a different pool of money.
6. **Same bank account = same account.** Don't count two names of one account as two accounts (a phantom difference appears).
7. **Owner/partner current accounts**: if a partner's account is the company's, transfers between the two are internal moves; private spending is separated, not treated as unrecorded withdrawals.
8. **Foreign-currency receipts** (e.g. AED) don't match a local-currency statement; keep them out of that match.
9. **Classify from the statement's own text** (type/party/sub-category at the start of the narration), never from text that includes the chat tail; test the classifier on vocabulary from the real statement, not the expected one.
10. **Open the content before linking contracts**: a document named like a lease was a shipping agreement. Search PDFs by *content* (a text map), not by filename.

## Reading receipts cheaply
- Local OCR is weak on Arabic receipts and Arabic-Indic digits. Prefer the app's own scanner; a missing amount in OCR does not mean the record is wrong.
- Non-ASCII zip filenames come as cp437 — fix encoding before searching.
- Keep a **master receipt map** (file hash, parent transfer, level of entry). Open it first; scan only new files (by hash).
- Inventory the volume before distributing work; never run many agents to read images that a local reader can handle.

## Reporting
- Before any figure: source, filter, date. One approved number on one page; a correction is announced openly.
- Define the figure (expense / settlement / receivable) before sending it up.
- Finish big jobs with a table: how many of how many, done, remaining, why.
- Never edit live data without a backup, a sample test and explicit approval; verify before/after.
- Test on a saved copy of **real** data before synthetic data.
