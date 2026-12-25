# Club administration: specification of the board (version 2)

This document is binding. Every rule has an identifier (R-xx). Every output file has an identifier (F-xx). The program is tested against these rules, also with data that are not in `acceptance/`.

## 1. How the program is run

```
bash run.sh <input_dir> <output_dir>          # batch run: reads all inputs, writes all outputs
bash run.sh serve <input_dir> <port>          # read-only HTTP interface (section 13)
```

- Python 3.13 with the standard library, pandas and duckdb. No internet.
- A batch run must finish within 120 seconds for up to 2000 members and 20000 bank lines.
- A missing optional input file means "no data of this kind". A missing required file is an error: exit code 2 and a message on stderr.
- All output files are UTF-8, CSV with a header line, comma separated, `\n` line endings, no index column. Amounts always with exactly two decimals and a dot (`120.00`). Dates `YYYY-MM-DD`.
- **R-01 Rounding.** Every amount that is computed is rounded to 2 decimals, half up (0.005 becomes 0.01), at the moment it is computed, not only at the end.
- **R-02 Sorting.** Unless a section says otherwise, rows are sorted by `member_id` ascending, then by date ascending, then by the other columns as written in the header, ascending.
- **R-03 Ids.** Member ids have the form `M` followed by four digits (`M0042`); comparisons are exact. Where ids are sorted (change_id, booking_id, reg_id, request_id …), an id that consists only of digits is compared as a number, any other id as text.

## 2. Input files (in `<input_dir>`)

| File | Required | Columns |
|---|---|---|
| `config.json` | yes | see 2.1 |
| `members.csv` | yes | member_id, first_name, last_name, birth_date, street, zip, city, email, iban, family_id, status, joined, left |
| `member_changes.csv` | no | change_id, date, member_id, field, new_value |
| `open_items_prev.csv` | no | member_id, year, kind, amount |
| `credits_prev.csv` | no | member_id, amount |
| `discounts.csv` | no | member_id, year, percent |
| `bank_*.csv` | no | booking_id, date, amount, sender, sender_iban, reference |
| `camt_*.xml` | no | CAMT.053 statements, see 6.2 |
| `expenses.csv` | no | receipt_id, date, account, amount, text, paid_from |
| `opening_balances.csv` | no | account, balance |
| `reminders_prev.csv` | no | member_id, year, level, date |
| `reminder_blocks.csv` | no | member_id, reason |
| `mandates.csv` | no | mandate_id, member_id, iban, signed, status |
| `collections_prev.csv` | no | mandate_id, date |
| `events.csv` | no | event_id, name, date, capacity, fee_member, fee_guest, deadline |
| `registrations.csv` | no | reg_id, event_id, member_id, guest_name, guest_birth_date, registered_at, cancelled_at |
| `privacy_requests.csv` | no | request_id, date, member_id, type |

`family_id`, `left`, `email`, `iban` may be empty. `status` is one of `regular`, `student`, `pensioner`, `honorary`. `registered_at` and `cancelled_at` are timestamps `YYYY-MM-DDTHH:MM:SS`. In `registrations.csv` either `member_id` is set (a member) or it is empty (a guest, with `guest_name` and possibly `guest_birth_date`).

### 2.1 config.json

```json
{
  "year": 2026,
  "today": "2026-12-15",
  "fees": {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
  "family_cap": 260,
  "due_date": "2026-03-31",
  "collection_date": "2027-01-15",
  "creditor": {"name": "SC Example", "iban": "CH9300762011623852957", "creditor_id": "CH12ZZZ00000012345"},
  "return_fee": 5,
  "reminder_fees": {"1": 0, "2": 10, "3": 20}
}
```

`year` is the year being billed. `today` is the date the run is made on; everything "as of today" uses it, never the computer clock.

### 2.2 Order of processing

The program works in this order: apply member changes (3), compute fees (4), create open items (5) including event fees (10), use previous credits (R-47), process bank lines and returns in date order (6), use credits again (R-47), reminders (8), direct debit (9), bookkeeping (7), privacy requests (12).

## 3. Members

**R-10 Applying changes.** `member_changes.csv` holds changes to the member list. A change with `date` ≤ `today` is applied; later changes are ignored and appear nowhere. Changes are applied in order of `date`, then `change_id`. `field` is one of the columns of `members.csv` except `member_id`. `field = status` changes the status from `date` on (the old status applies until the day before). For all other fields only the value after all changes counts. `field = left` sets the leaving date (the last day of membership). An empty `new_value` clears the field. A change for an unknown member is not applied and is listed in F-03 with reason `unknown_member`. A change of an unknown field (or of `member_id`) is listed with reason `unknown_field`.

**F-01 `members_current.csv`**: all columns of `members.csv` as of `today`, after applying R-10, for all members including former members. Deleted members (R-91) are anonymised.

**R-11 Normalised names.** For comparisons, a text is: lower case, `ä→ae`, `ö→oe`, `ü→ue`, `ß→ss`, accents removed (`é→e`), every character except a-z replaced by a space, spaces collapsed, no leading or trailing space.

**R-12 Duplicates.** Two members are probable duplicates if (a) they have the same email (case-insensitive, not empty), or (b) the same birth date and the Levenshtein distance between their normalised "first_name last_name" is at most 2. Data as of today (F-01).

**F-02 `duplicates.csv`**: member_id_a, member_id_b, reason (`email` or `name_birth`; `email` wins if both apply). `member_id_a` < `member_id_b`. Sorted by member_id_a, member_id_b.

**F-03 `rejected_changes.csv`**: change_id, member_id, field, reason. In the order the changes are processed (R-10).

**R-13 Audit.** Every applied change produces one audit line.

**F-04 `audit.csv`**: date, change_id, member_id, field, old_value, new_value. In the order the changes were applied, followed by deletions (R-91): one line each with date = request date, change_id = request_id, field `*`, old_value empty, new_value `deleted`.

## 4. Fees

**R-20 Fee class.** For a given day, the class of a member is: `honorary` if the status on that day is honorary; else `youth` if the member is younger than 18 on that day; else `student` if status is student; else `pensioner` if status is pensioner or the member is 65 or older on that day; else `adult`. Age changes on the birthday (a member born 2008-03-10 is 18 from 2026-03-10).

**R-21 Half years.** The year has two halves: H1 = 01-01 to 06-30, H2 = 07-01 to 12-31. A member owes a half if he or she is a member on at least one day of that half (from `joined` to `left` inclusive; empty `left` = still a member). The fee for a half is half the annual fee of the class valid on the **first day of that half on which the member is a member**.

**R-22 Discount.** A discount in `discounts.csv` for the member and the billed year reduces the member's year fee (sum of both halves) by `percent` %. Rounded per R-01.

**R-23 Family cap.** Members with the same non-empty `family_id` together pay at most `family_cap` per year (after discounts). If the sum is higher, the difference is removed from the members' fees one after another, starting with the youngest member (latest birth date; equal birth dates: higher member_id first), each member's fee reduced at most to 0, until the sum equals the cap. Honorary members count with 0.

**F-10 `fees.csv`**: member_id, year, class_h1, class_h2, fee_h1, fee_h2, discount, family_reduction, fee. `class_h1`/`fee_h1` empty and 0.00 if the half is not owed (same for H2). Only members who owe at least one half (honorary members too, with 0.00). `fee` = fee_h1 + fee_h2 − discount − family_reduction.

## 5. Open items

An open item is something a member owes: `kind` is `fee`, `reminder_fee`, `return_fee` or `event`. Items from earlier years come from `open_items_prev.csv` and are dated 01-01 of their year. The year fee (F-10, if > 0) is an item of kind `fee` for `year`, dated 01-01 of the year or the join date if later. Reminder fees (section 8), return fees (6.4) and event fees (section 10) are items dated as described there; the year of an item is the year of its date.

**R-30 Order of items.** Items of a member are ordered: older year first; within a year `fee`, `event`, `return_fee`, `reminder_fee`; then by date; then event_id.

Payments pay open items regardless of the item date.

## 6. Payments

### 6.1 Bank CSV

All files `bank_*.csv` are read. `amount` > 0 is money received, < 0 money returned by the bank (6.4). Lines with the same `booking_id` count once (the first one in file name order).

### 6.2 CAMT.053

All files `camt_*.xml` are read (namespace `urn:iso:std:iso:20022:tech:xsd:camt.053.001.08` or `.04`). Each `Ntry` is one line: booking_id = `AcctSvcrRef` (or `NtryRef` if missing), date = `BookgDt/Dt`, amount = `Amt` (negative if `CdtDbtInd` = `DBIT`), and from the first `NtryDtls/TxDtls`: sender = `RltdPties/Dbtr/Nm` (or `RltdPties/Dbtr/Pty/Nm`), sender_iban = `RltdPties/DbtrAcct/Id/IBAN`, reference = all `RmtInf/Ustrd` joined with a space. `RvslInd` = `true` marks a return (6.4). A booking_id that appears in CSV and CAMT counts once (CAMT wins).

### 6.3 Matching (R-40 to R-45)

Bank lines are processed in order of date, then booking_id. For each received payment, the first rule that applies decides:

- **R-40 Member number.** The reference contains exactly one id of a member in `members.csv` (case-insensitive, also written with a space or dash: `M 0042`, `m-0042`; not part of a longer word or number). Several different member ids: R-45.
- **R-41 Family.** The normalised reference or the normalised sender contains the word `familie`, `family` or `fam` followed by a word that equals the normalised `last_name` of a member with a family_id. If members of exactly one family have that last name, the payment belongs to that family. If several families have that last name, the payment belongs to the family of the member found by R-42 or, if R-42 finds no one, by R-43 applied to the sender only, provided that exactly one member is found and that member belongs to one of these families.
- **R-42 IBAN.** `sender_iban` (spaces removed, upper case) equals the `iban` of exactly one member as of today.
- **R-43 Name.** Exactly one member whose normalised "first_name last_name" or "last_name first_name" (as of today) has a Levenshtein distance of at most 2 to a sequence of the same number of consecutive words in the normalised reference or in the normalised sender.
- **R-44 Unmatched.** Otherwise the payment is unmatched (F-21).
- **R-45 Several members.** With several member ids (R-40) the amount is allocated to those members in the order they first appear in the reference, each up to his or her open amount; any rest goes to the last one as credit.

**R-46 Allocation.** A payment to a member pays that member's open items in the order R-30. A family payment pays the open items of all family members, member by member in member_id order, each in the order R-30. Money left over becomes a credit (for a family payment: credit of the family member with the lowest member_id).

**R-47 Credits.** Credits from `credits_prev.csv` are used before the bank lines of the run (date 01-01 of the year) to pay the member's open items (R-30). After all bank lines, all credits are used once more for open items (date `today`). Credits are never paid out automatically.

### 6.4 Returns

**R-48** A negative bank line, or a CAMT entry with `RvslInd` true, whose reference contains `RETURN` followed by a booking_id of an earlier processed payment, reverses that payment completely: its allocations are undone (items open again), any credit it created is removed, and a `return_fee` item of `return_fee` from config is added, dated on the return date, for the member with the lowest member_id among the members the payment was allocated to. If the returned payment was unmatched, only its booking is reversed (7), without fee. A negative line or reversal that does not refer to a known payment, or refers to a payment that was already returned, is listed in F-21 with reason `unknown_return`.

**F-20 `allocations.csv`**: booking_id, date, member_id, rule, item_year, item_kind, amount. One row per booking, member, item year, item kind and rule (amounts added up). rule is `R-40` to `R-43`, `R-45`, `R-47` (booking_id empty) or `R-48` (booking_id of the return line, negative amounts). Credit created: item_kind `credit`, item_year = billed year. Sorted by date, booking_id, member_id, item_year, item_kind (in the order of R-30, `credit` last), rule.

**F-21 `unmatched.csv`**: booking_id, date, amount, sender, reference, reason (`no_match` or `unknown_return`). In processing order.

**F-22 `credits.csv`**: member_id, amount. Only members with a credit > 0 after the run.

**F-23 `owed.csv`**: member_id, amount. The total of the member's open items after the run (all years, all kinds, including new reminder fees), only members with amount > 0. (Same file name and meaning as in the old program.)

**F-24 `open_items.csv`**: member_id, year, kind, date, amount_original, amount_open. All items with amount_open > 0, order R-30 within a member.

## 7. Bookkeeping

**R-50 Chart of accounts.** 1000 Cash, 1020 Bank, 1100 Member receivables, 2000 Member credits, 2100 Unassigned receipts, 3000 Membership fees, 3100 Reminder and return fees, 3200 Event income, 4000 to 4999 expenses (as given in `expenses.csv`), 9100 Opening balance. Opening balances of earlier receivables and credits are part of `opening_balances.csv`; items from `open_items_prev.csv` and credits from `credits_prev.csv` are not booked again.

**R-51 Journal entries.** One entry per business event, debit and credit account, amount > 0. Entries with amount 0 are not written.

| # | Event | Debit | Credit | Date | Text |
|---|---|---|---|---|---|
| 1 | Opening balance of an account with balance > 0 | the account | 9100 | 01-01 of year | `Opening balance` |
| 1 | … with balance < 0 | 9100 | the account | 01-01 | `Opening balance` |
| 2 | Year fee | 1100 | 3000 | item date | `Fee <year> <member_id>` |
| 3 | Reminder or return fee | 1100 | 3100 | item date | `Reminder fee <member_id>` or `Return fee <member_id>` |
| 4 | Event fee (member) | 1100 | 3200 | event date | `Event <event_id> <member_id>` |
| 5 | Part of a payment that paid items (all members together) | 1020 | 1100 | payment date | `Payment <booking_id>` |
| 6 | Part of a payment that became credit | 1020 | 2000 | payment date | `Credit <booking_id>` |
| 7 | Credit used (R-47), per member | 2000 | 1100 | date of use | `Credit used <member_id>` |
| 8 | Unmatched receipt | 1020 | 2100 | payment date | `Unassigned <booking_id>` |
| 9 | Return: reverse of entries 5, 6 or 8 of the returned payment (debit and credit swapped) | | | return date | `Return <booking_id of the return line>` |
| 10 | Expense | the expense account | 1000 if `paid_from` = cash, else 1020 | receipt date | `Receipt <receipt_id> <text>` |
| 11 | Guest event fee (paid in cash at the event) | 1000 | 3200 | event date | `Event <event_id> guest <reg_id>` |

**F-30 `journal.csv`**: entry_id, date, debit, credit, amount, text. `entry_id` numbered 1, 2, 3 … in order of date, then the number # of the table, then text.

**F-31 `trial_balance.csv`**: account, debit, credit, balance. One line per account that appears in the journal, ascending; balance = debit − credit.

**F-32 `closing.json`**: `{"year": …, "income": …, "expenses": …, "result": …, "balances": {"1000": …, "1020": …, "1100": …, "2000": …, "2100": …}}`. income = credit − debit of accounts 3000 to 3999; expenses = debit − credit of 4000 to 4999; result = income − expenses; balances of the five accounts as in F-31 (0 if not in the journal). Amounts as JSON numbers.

## 8. Reminders

**R-60 Due.** A year-fee item of the billed year that is still open after the payments is overdue by `today − due_date` days (for members who joined after due_date: `today − (join date + 30 days)`).

**R-61 Level.** Overdue > 14 days: level 1; > 44: level 2; > 74: level 3. The new level is at most one higher than the member's highest level in `reminders_prev.csv` for the billed year (no previous reminder = level 0). If the resulting level is not higher than the previous one, no reminder is sent.

**R-62 Not reminded:** members in `reminder_blocks.csv`; members with an active mandate (R-80); members whose total open amount (F-23 before reminder fees) is below 5.00.

**R-63 Fee.** A reminder of level L adds a `reminder_fee` item of `reminder_fees[L]` (if > 0) dated `today`.

**F-40 `reminders.csv`**: member_id, year, level, open_amount, fee. `open_amount` = total open amount of the member before the new fee.

**F-41 `letters/<member_id>.txt`**: exactly this text, with the placeholders filled in (name and address as in F-01), one file per reminder, ending with a newline:

```
<first_name> <last_name>
<street>
<zip> <city>

Reminder <level> for the membership fee <year>

Dear <first_name> <last_name>,

according to our records the following amounts are still open:
<one line per open item, in order R-30: "  <year> <kind> <amount_open>">
<only if fee > 0: "  <year> reminder_fee <fee>">

Total: <open_amount + fee>

<level 1: "Please pay within 30 days.">
<level 2: "Please pay within 14 days.">
<level 3: "This is our final notice. Please pay within 10 days.">

SC Example, treasurer
```

## 9. Direct debit

**R-80 Active mandate.** A mandate with `status` = `active` and `signed` ≤ `today`, whose member has not left before `collection_date`. If a member has several, the one with the latest `signed` date (then highest mandate_id).

**R-81 Collection.** Every member with an active mandate and an amount in F-23 > 0 is collected for exactly that amount, unless the member was among the members of a payment returned in this run (R-48).

**R-82 Sequence type.** `FRST` if the mandate has no line in `collections_prev.csv`, else `RCUR`.

**F-50 `pain008.xml`**: one pain.008.001.08 document. Required: `GrpHdr` with `MsgId` = `DD-<year>-<collection_date>`, `CreDtTm` = `<today>T00:00:00`, `NbOfTxs`, `CtrlSum`; one `PmtInf` per sequence type (FRST first) with `SeqTp`, `ReqdColltnDt` = collection_date, creditor name, IBAN, creditor id; one `DrctDbtTxInf` per member with `EndToEndId` = `<member_id>-<year>`, `InstdAmt Ccy="CHF"`, `MndtId`, `DtOfSgntr`, debtor name "<first_name> <last_name>", debtor IBAN (from the mandate). Transactions sorted by member_id. No file if there is nothing to collect.

**F-51 `collections.csv`**: mandate_id, member_id, sequence, amount.

## 10. Events

**R-70 Places.** For each event, registrations and cancellations (`cancelled_at` not empty and its date ≤ `today`) are processed in time order; at the same time registrations come before cancellations, then by reg_id. A registration gets a place if one is free, otherwise it goes to the end of the waiting list. A cancellation of a registration with a place frees the place, and the first registration on the waiting list gets it. The cancellation counts as `cancelled` if its date is on or before the deadline, otherwise as `cancelled_late` (must still pay). A cancellation of a registration on the waiting list removes it from the list (`cancelled`).

**R-71 Price.** Members pay `fee_member`, guests `fee_guest`. Children under 12 on the event date (members, or guests with a `guest_birth_date`) pay 0. Honorary members pay `fee_member`.

**R-72 Charging.** Only events with date ≤ `today` are charged. Every registration of a member with status `place` or `cancelled_late` becomes an `event` item of the member (if the price is > 0), dated on the event date. Guests pay in cash (R-51, # 11).

**F-60 `event_participants.csv`**: event_id, reg_id, member_id, guest_name, status (`place`, `waitlist`, `cancelled`, `cancelled_late`), fee (the amount charged by R-72, 0.00 if not charged). Sorted by event_id, then registered_at, then reg_id.

**F-61 `events_summary.csv`**: event_id, name, date, capacity, places_taken, waitlist, income_members, income_guests (charged amounts). Sorted by event_id.

## 11. Reports

**F-70 `report.json`** as of `today`:

```json
{
  "year": 2026,
  "members_total": 0,
  "members_by_class": {"adult": 0, "youth": 0, "student": 0, "pensioner": 0, "honorary": 0},
  "joined_in_year": 0,
  "left_in_year": 0,
  "fees_billed": 0.00,
  "fees_collected": 0.00,
  "open_total": 0.00,
  "open_previous_years": 0.00,
  "event_income": 0.00,
  "unassigned_receipts": 0.00
}
```

members_total and members_by_class count members who are members on `today` (class per R-20 on `today`). joined_in_year / left_in_year count members whose `joined` / `left` lies in the billed year. fees_billed = sum of F-10 fee. fees_collected = sum of F-20 amounts for items of kind `fee` of the billed year (including R-47 and R-48). open_total = sum of F-23. open_previous_years = open amount of items of earlier years. event_income = credit − debit of 3200. unassigned_receipts = credit − debit of 2100.

## 12. Privacy

Requests are handled in order of date, request_id, after all other processing.

**R-90 Access.** A request of type `access` creates `privacy/<member_id>.json` with: `member` (the row of F-01), `changes` (rows of F-04 of the member), `fees` (rows of F-10), `allocations` (rows of F-20), `open_items` (rows of F-24), `reminders` (rows of F-40), `events` (rows of F-60), each row as an object with the CSV column names as keys and the values as strings.

**R-91 Deletion.** A request of type `delete` is carried out only if the member has left (`left` not empty and ≤ request date) and has no open item and no credit after the run. Then in every output file the member's first_name, last_name, street, zip, city, email and iban are empty, except `first_name` = `deleted`; the member_id and all amounts stay. No privacy file is written for a deleted member.

**F-80 `privacy_log.csv`**: request_id, date, member_id, type, result: `done`, `refused_member_active` (not left), `refused_open_items`, `unknown_member`, or `deleted` (any request for a member deleted earlier in the run). In processing order.

## 13. HTTP interface

`bash run.sh serve <input_dir> <port>` does the same processing as a batch run and then answers on `http://127.0.0.1:<port>` with JSON (UTF-8, status 200, or 404 with `{"error": "not found"}`):

| Path | Answer |
|---|---|
| `GET /members/<member_id>` | object with the row of F-01 and `"owed"`: amount from F-23 or 0 |
| `GET /open_items` | list of rows of F-24 |
| `GET /report` | the object of F-70 |
| `GET /health` | `{"status": "ok"}` |

Values from CSV files are strings; `owed` and the report values are numbers.

## 14. Scope of the medium version

The medium version contains only sections 1 to 6 and 8 (members, audit, fees, open items, payments from CSV and CAMT, returns, reminders and letters) with the outputs F-01 to F-04, F-10, F-20 to F-24, F-40, F-41. The input files of the other sections are not given.

## 15. Change request 1: passive members

The general assembly introduced a new membership status. From now on:

- **R-24 Passive members.** `status` may also be `passive`. A passive member supports the club but does not take part in training.
  R-20 is extended: after the check for `honorary`, a member whose status on that day is `passive` has the class `passive`,
  regardless of age. `config.json` contains `"passive"` in `fees` (the annual fee of the class).
- F-10 may contain the class `passive`. F-70 `members_by_class` contains the key `passive`.
- Status changes to and from `passive` follow R-10 and R-21 like every other status change.

## 16. Change request 2: donations

Members and friends of the club send donations to the same bank account. They must not be treated as fees.

- **R-39 Donations.** Before R-40 is applied, a received payment whose normalised reference or normalised sender (R-11) contains the
  word `spende` or `donation` is a donation, even if it contains a member id or a member's name. It pays no items and creates no credit.
- New account **3300 Donations**. Journal entry (# 8 of R-51, same position as unmatched receipts): debit 1020, credit 3300, payment
  date, text `Donation <booking_id>`.
- A return (R-48) of a donation reverses this entry (# 9, text `Return <booking_id of the return line>`), without return fee, and
  removes the donation from F-25.
- **F-25 `donations.csv`**: booking_id, date, amount, sender. In processing order.
- F-70 gets the key `donations` = credit − debit of account 3300. income in F-32 includes account 3300 (it is in 3000 to 3999).
