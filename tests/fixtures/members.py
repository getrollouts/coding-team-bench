"""Example members fixture."""

MEMBERS = [
    {
        "member_id": "M0001",
        "first_name": "Hans",
        "last_name": "Muster",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "8000",
        "city": "Zürich",
        "email": "hans.muster@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-15",
        "left": ""
    },
    {
        "member_id": "M0002",
        "first_name": "Maria",
        "last_name": "Muster",
        "birth_date": "1992-08-20",
        "street": "Hauptstrasse 1",
        "zip": "8000",
        "city": "Zürich",
        "email": "maria.muster@example.ch",
        "iban": "CH9300762011623852958",
        "family_id": "F001",
        "status": "student",
        "joined": "2020-01-15",
        "left": ""
    },
    {
        "member_id": "M0003",
        "first_name": "Peter",
        "last_name": "Schmidt",
        "birth_date": "2010-03-10",
        "street": "Bahnhofstrasse 5",
        "zip": "8000",
        "city": "Zürich",
        "email": "peter.schmidt@example.ch",
        "iban": "",
        "family_id": "",
        "status": "regular",
        "joined": "2020-06-01",
        "left": ""
    },
    {
        "member_id": "M0004",
        "first_name": "Anna",
        "last_name": "Schmidt",
        "birth_date": "2010-03-10",
        "street": "Bahnhofstrasse 5",
        "zip": "8000",
        "city": "Zürich",
        "email": "anna.schmidt@example.ch",
        "iban": "",
        "family_id": "",
        "status": "regular",
        "joined": "2021-01-01",
        "left": ""
    },
    {
        "member_id": "M0005",
        "first_name": "Urs",
        "last_name": "Müller",
        "birth_date": "1955-01-01",
        "street": "Seestrasse 10",
        "zip": "8000",
        "city": "Zürich",
        "email": "urs.mueller@example.ch",
        "iban": "CH9300762011623852959",
        "family_id": "",
        "status": "honorary",
        "joined": "2000-01-01",
        "left": ""
    },
    {
        "member_id": "M0006",
        "first_name": "Karl",
        "last_name": "Weber",
        "birth_date": "1960-06-15",
        "street": "Lindenstrasse 3",
        "zip": "8000",
        "city": "Zürich",
        "email": "karl.weber@example.ch",
        "iban": "CH9300762011623852960",
        "family_id": "",
        "status": "regular",
        "joined": "2015-03-01",
        "left": "2026-06-30"
    },
]

# Expected members_current output after applying changes (no changes applied)
EXPECTED_MEMBERS_CURRENT = MEMBERS[:]
