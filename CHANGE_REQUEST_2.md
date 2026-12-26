# Change request 2 from the board

The board decided a change. It is now part of CLIENT_SPEC.md (below), and the acceptance data in acceptance/ were replaced by new data sets that include the change.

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
