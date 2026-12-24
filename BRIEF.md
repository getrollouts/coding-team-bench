# Club administration for our sports club

I'm the volunteer treasurer of a sports club with about 400 members. Last year you built us a small program that works out the yearly fees and matches bank payments. It worked, and now the board wants to replace all our spreadsheets with one program. I'm not a programmer, so I asked our board to write down exactly what we need. That is the file CLIENT_SPEC.md. Where this letter and CLIENT_SPEC.md disagree, CLIENT_SPEC.md is right.

What we need, in my words:

- **Members.** Our member list with history: people change address, become students, retire, leave the club. Changes have a date and must take effect from that date. Sometimes the same person is in the list twice, and we want the program to point that out.
- **Fees.** What everybody owes per year, with half-year rules for people who join or leave, families who never pay more than a cap, honorary members, and some personal discounts the board agreed on. Old debts from earlier years must not be forgotten.
- **Payments.** We get bank statements as CSV and, from our new bank, as CAMT.053 XML files. The program must figure out who paid for whom, also with misspelled names, member numbers in the text, family payments, payments in parts, overpayments and payments that the bank sends back.
- **Bookkeeping.** Proper double-entry bookkeeping with our chart of accounts, our receipts for expenses, a trial balance and the year-end closing for the auditor.
- **Reminders.** Reminder letters in three levels with fees, but never to people the board has blocked from reminders.
- **Direct debit.** Members who signed a SEPA mandate are collected automatically; the bank wants a pain.008 XML file.
- **Events.** Our events with limited places, a waiting list, member and guest prices, and cancellations.
- **Reports.** A yearly report for the general assembly and a list of open items.
- **Privacy.** Members may ask what we store about them, and former members may ask us to delete their data.
- **Audit log.** Every change to member data must be traceable.
- **Look-up while on the phone.** A small local web interface (JSON is fine) so the board can look up a member or the open items.

I will run it on my laptop. Our example files are in the folder `examples/`. The board also prepared test data with results they checked by hand; those are in `acceptance/`.
