# The brief

This is the complete task. Every run, solo or team, receives exactly this text and the two
files in `examples/`.

---

I'm the volunteer treasurer of a small sports club with about 180 members. Every year I lose
several weekends to spreadsheets, and I'd like a small program I can run on my laptop
instead. I'm not a programmer.

It should keep our member list: name, date of birth, address, email, the date they joined,
and which members belong to the same family. Some members are honorary members.

It should work out what everybody owes for the year. Adults pay 120, children and teenagers
under 18 pay 60, students and pensioners pay 80. A family never pays more than 260 in total.
Anyone who joins after the end of June pays half for that year. Honorary members pay
nothing.

Every month I download our bank payments as a file (example attached). The program should
figure out who paid what. People write all sorts of things in the payment text: misspelled
names, their member number, "Familie Huber", sometimes one parent pays for the whole family,
sometimes people pay in two parts or pay too much.

I want to know who still owes money and how much, and I'd like friendly reminder letters as
text files. If someone still hasn't paid 30 days after the first reminder, the second
reminder adds a fee of 10.

For the general assembly I need a yearly summary: income per category, what is still open,
and a list of payments I couldn't match to anyone.

My data must never get lost, even if something goes wrong halfway through.

One thing is fixed because the board's spreadsheet needs it: at the end there must be a file
`owed.csv` with exactly two columns, `member_id` and `amount`, one line per member who still
owes money.

Attached: `examples/members.csv` and `examples/bank.csv`.
