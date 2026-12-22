"""Acceptance test for example_scenario."""
import subprocess
import tempfile
import os
import csv

def test_example_scenario():
    members_csv = (
        "member_id,name,birth_date,address,email,joined,family_id,status\n"
        "M001,Anna Huber,1984-03-12,\"Dorfstrasse 4, 5079 Zeihen\",anna.huber@example.ch,2015-02-01,F01,regular\n"
        "M002,Thomas Huber,1982-07-30,\"Dorfstrasse 4, 5079 Zeihen\",t.huber@example.ch,2015-02-01,F01,regular\n"
        "M003,Lea Huber,2012-05-09,\"Dorfstrasse 4, 5079 Zeihen\",,2018-03-15,F01,regular\n"
        "M004,Nico Huber,2015-11-21,\"Dorfstrasse 4, 5079 Zeihen\",,2021-04-01,F01,regular\n"
        "M005,Marco Bianchi,1990-01-17,\"Bahnhofstrasse 12, 5070 Frick\",marco.bianchi@example.ch,2019-08-20,,regular\n"
        "M006,Sandra Meier,1957-09-02,\"Hauptstrasse 33, 5070 Frick\",,2003-01-01,,pensioner\n"
        "M007,Jonas Keller,2003-04-25,\"Schulweg 7, 5072 Oeschgen\",jonas.k@example.ch,2022-09-01,,student\n"
        "M008,Ruth Brunner,1948-12-11,\"Lindenweg 2, 5070 Frick\",,1975-05-01,,honorary\n"
        "M009,Laura Steiner,2009-02-14,\"Rebbergstrasse 9, 5073 Gipf-Oberfrick\",,2024-03-01,F02,regular\n"
        "M010,Patrick Steiner,1976-10-19,\"Rebbergstrasse 9, 5073 Gipf-Oberfrick\",p.steiner@example.ch,2024-03-01,F02,regular\n"
        "M011,Beat Frei,1979-06-06,\"M\u00fchleweg 15, 5074 Eiken\",beat.frei@example.ch,2026-08-15,,regular\n"
        "M012,Claudia M\u00fcller,1988-10-03,\"Sonnenrain 1, 5070 Frick\",claudia.mueller@example.ch,2017-01-10,,regular\n"
        "M013,Stefan M\u00fcller,1993-02-27,\"Feldstrasse 21, 5075 Hornussen\",stefan.m@example.ch,2020-05-05,,regular\n"
        "M014,Fabienne Schmid,2001-08-08,\"Kirchgasse 3, 5070 Frick\",fabienne.schmid@example.ch,2023-02-01,,student\n"
        "M015,Urs Weber,1955-04-30,\"Bergstrasse 40, 5079 Zeihen\",,1990-03-01,,pensioner\n"
        "M016,Mia Weber,2008-12-31,\"Ahornweg 8, 5070 Frick\",mia.weber@example.ch,2022-01-15,,regular\n"
        "M017,Daniel Graf,1985-05-16,\"Gartenstrasse 6, 5072 Oeschgen\",daniel.graf@example.ch,2026-07-01,,regular\n"
        "M018,Elena Rossi,1995-12-02,\"Bahnhofplatz 2, 5070 Frick\",elena.rossi@example.ch,2021-06-01,,regular\n"
        "M019,Kevin Baumann,2010-03-03,\"Wiesenweg 11, 5074 Eiken\",,2026-06-30,,regular\n"
        "M020,Peter Zimmermann,1972-01-08,\"Obere Gasse 5, 5075 Hornussen\",peter.z@example.ch,2011-04-01,F03,regular\n"
        "M021,Sabine Zimmermann,1974-09-25,\"Obere Gasse 5, 5075 Hornussen\",sabine.z@example.ch,2011-04-01,F03,regular\n"
        "M022,Tim Zimmermann,2006-08-01,\"Obere Gasse 5, 5075 Hornussen\",tim.z@example.ch,2014-04-01,F03,student\n"
        "M023,Hans Fischer,1944-07-14,\"Rosenweg 1, 5070 Frick\",,1968-01-01,,honorary\n"
        "M024,Nadine Lehmann,1991-11-11,\"Talstrasse 18, 5073 Gipf-Oberfrick\",nadine.lehmann@example.ch,2018-09-01,,regular"
    )
    bank_csv = (
        "date,amount,sender,reference\n"
        "2026-01-15,260.00,Thomas Huber,Mitgliederbeitrag Familie Huber 2026\n"
        "2026-01-20,120.00,Marco Bianchi,Beitrag 2026 M005\n"
        "2026-02-03,80.00,S. Meier,Jahresbeitrag\n"
        "2026-02-10,40.00,Jonas Keller,Beitrag Teil 1\n"
        "2026-02-14,180.00,P. Steiner,Familie Steiner\n"
        "2026-03-01,120.00,Claudia Mueller,Mitgliederbeitrag\n"
        "2026-03-05,150.00,Elena Rossi,Beitrag 2026\n"
        "2026-03-10,40.00,Jonas Keller,Beitrag Teil 2\n"
        "2026-03-22,60.00,Fabienne Schmidt,M014 Beitrag\n"
        "2026-04-02,80.00,Hr. Weber,Beitrag Urs\n"
        "2026-04-18,50.00,R. Kunz,Spende Grillfest\n"
        "2026-05-07,120.00,N. Lehmann,Mitgliedschaft\n"
        "2026-06-12,60.00,Baumann Kevin,Beitrag\n"
        "2026-09-01,60.00,Beat Frei,Beitrag 2026\n"
        "2026-09-14,35.00,Sammelkonto Kuchenverkauf,Kuchenstand Dorffest\n"
        "2026-10-02,100.00,Zimmermann,Familie Zimmermann Teilzahlung\n"
        "2026-11-03,100.00,Sabine Zimmermann,Rest Familie"
    )
    expected_owed = [
        {"member_id": "M013", "amount": 120.00},
        {"member_id": "M014", "amount": 20.00},
        {"member_id": "M016", "amount": 60.00},
        {"member_id": "M017", "amount": 60.00},
        {"member_id": "M020", "amount": 22.50},
        {"member_id": "M021", "amount": 22.50},
        {"member_id": "M022", "amount": 15.00},
    ]

    with tempfile.TemporaryDirectory() as tmpdir:
        members_path = os.path.join(tmpdir, "members.csv")
        bank_path = os.path.join(tmpdir, "bank.csv")
        out_path = os.path.join(tmpdir, "output")

        with open(members_path, "w") as f:
            f.write(members_csv)
        with open(bank_path, "w") as f:
            f.write(bank_csv)
        os.makedirs(out_path)

        result = subprocess.run(
            ["bash", "run.sh", members_path, bank_path, out_path],
            capture_output=True, text=True, timeout=60
        )
        assert result.returncode == 0, f"run.sh failed: {result.stderr}"

        owed_path = os.path.join(out_path, "owed.csv")
        assert os.path.exists(owed_path), "owed.csv not created"

        with open(owed_path, "r") as f:
            reader = csv.DictReader(f)
            actual_owed = list(reader)

        # Compare member_id and amount (2 decimal places)
        actual = [(row["member_id"], round(float(row["amount"]), 2)) for row in actual_owed]
        expected = [(e["member_id"], e["amount"]) for e in expected_owed]

        assert actual == expected, f"Expected {expected}, got {actual}"
