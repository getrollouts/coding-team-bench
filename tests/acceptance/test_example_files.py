"""Acceptance test for scenario: example_files"""
import csv
import os
import subprocess
import tempfile


def test_example_files():
    """Test scenario: example_files - covers adult_fee, child_fee, student_fee, pensioner_fee, honorary_fee, family_cap, late_joining_half_fee, member_id_reference, family_payment, partial_payment, split_payment, overpayment, misspelled_name, unmatched_payment, name_matching_abbreviation, name_matching_title, name_matching_reversed, name_matching_umlaut, rest_family_payment."""
    scenario = {
        "members_csv": 'member_id,name,birth_date,address,email,joined,family_id,status\nM001,Anna Huber,1984-03-12,"Dorfstrasse 4, 5079 Zeihen",anna.huber@example.ch,2015-02-01,F01,regular\nM002,Thomas Huber,1982-07-30,"Dorfstrasse 4, 5079 Zeihen",t.huber@example.ch,2015-02-01,F01,regular\nM003,Lea Huber,2012-05-09,"Dorfstrasse 4, 5079 Zeihen",,2018-03-15,F01,regular\nM004,Nico Huber,2015-11-21,"Dorfstrasse 4, 5079 Zeihen",,2021-04-01,F01,regular\nM005,Marco Bianchi,1990-01-17,"Bahnhofstrasse 12, 5070 Frick",marco.bianchi@example.ch,2019-08-20,,regular\nM006,Sandra Meier,1957-09-02,"Hauptstrasse 33, 5070 Frick",,2003-01-01,,pensioner\nM007,Jonas Keller,2003-04-25,"Schulweg 7, 5072 Oeschgen",jonas.k@example.ch,2022-09-01,,student\nM008,Ruth Brunner,1948-12-11,"Lindenweg 2, 5070 Frick",,1975-05-01,,honorary\nM009,Laura Steiner,2009-02-14,"Rebbergstrasse 9, 5073 Gipf-Oberfrick",,2024-03-01,F02,regular\nM010,Patrick Steiner,1976-10-19,"Rebbergstrasse 9, 5073 Gipf-Oberfrick",p.steiner@example.ch,2024-03-01,F02,regular\nM011,Beat Frei,1979-06-06,"Mühleweg 15, 5074 Eiken",beat.frei@example.ch,2026-08-15,,regular\nM012,Claudia Müller,1988-10-03,"Sonnenrain 1, 5070 Frick",claudia.mueller@example.ch,2017-01-10,,regular\nM013,Stefan Müller,1993-02-27,"Feldstrasse 21, 5075 Hornussen",stefan.m@example.ch,2020-05-05,,regular\nM014,Fabienne Schmid,2001-08-08,"Kirchgasse 3, 5070 Frick",fabienne.schmid@example.ch,2023-02-01,,student\nM015,Urs Weber,1955-04-30,"Bergstrasse 40, 5079 Zeihen",,1990-03-01,,pensioner\nM016,Mia Weber,2008-12-31,"Ahornweg 8, 5070 Frick",mia.weber@example.ch,2022-01-15,,regular\nM017,Daniel Graf,1985-05-16,"Gartenstrasse 6, 5072 Oeschgen",daniel.graf@example.ch,2026-07-01,,regular\nM018,Elena Rossi,1995-12-02,"Bahnhofplatz 2, 5070 Frick",elena.rossi@example.ch,2021-06-01,,regular\nM019,Kevin Baumann,2010-03-03,"Wiesenweg 11, 5074 Eiken",,2026-06-30,,regular\nM020,Peter Zimmermann,1972-01-08,"Obere Gasse 5, 5075 Hornussen",peter.z@example.ch,2011-04-01,F03,regular\nM021,Sabine Zimmermann,1974-09-25,"Obere Gasse 5, 5075 Hornussen",sabine.z@example.ch,2011-04-01,F03,regular\nM022,Tim Zimmermann,2006-08-01,"Obere Gasse 5, 5075 Hornussen",tim.z@example.ch,2014-04-01,F03,student\nM023,Hans Fischer,1944-07-14,"Rosenweg 1, 5070 Frick",,1968-01-01,,honorary\nM024,Nadine Lehmann,1991-11-11,"Talstrasse 18, 5073 Gipf-Oberfrick",nadine.lehmann@example.ch,2018-09-01,,regular',
        "bank_csv": 'date,amount,sender,reference\n2026-01-15,260.00,Thomas Huber,Mitgliederbeitrag Familie Huber 2026\n2026-01-20,120.00,Marco Bianchi,Beitrag 2026 M005\n2026-02-03,80.00,S. Meier,Jahresbeitrag\n2026-02-10,40.00,Jonas Keller,Beitrag Teil 1\n2026-02-14,180.00,P. Steiner,Familie Steiner\n2026-03-01,120.00,Claudia Mueller,Mitgliederbeitrag\n2026-03-05,150.00,Elena Rossi,Beitrag 2026\n2026-03-10,40.00,Jonas Keller,Beitrag Teil 2\n2026-03-22,60.00,Fabienne Schmidt,M014 Beitrag\n2026-04-02,80.00,Hr. Weber,Beitrag Urs\n2026-04-18,50.00,R. Kunz,Spende Grillfest\n2026-05-07,120.00,N. Lehmann,Mitgliedschaft\n2026-06-12,60.00,Baumann Kevin,Beitrag\n2026-09-01,60.00,Beat Frei,Beitrag 2026\n2026-09-14,35.00,Sammelkonto Kuchenverkauf,Kuchenstand Dorffest\n2026-10-02,100.00,Zimmermann,Familie Zimmermann Teilzahlung\n2026-11-03,100.00,Sabine Zimmermann,Rest Familie',
        "expected_owed": [{"member_id": "M013", "amount": 120}, {"member_id": "M014", "amount": 20.0}, {"member_id": "M016", "amount": 120}, {"member_id": "M017", "amount": 60.0}, {"member_id": "M020", "amount": 27.69}, {"member_id": "M021", "amount": 27.69}, {"member_id": "M022", "amount": 18.46}],
    }

    with tempfile.TemporaryDirectory() as tmpdir:
        members_file = os.path.join(tmpdir, "members.csv")
        bank_file = os.path.join(tmpdir, "bank.csv")
        out_dir = os.path.join(tmpdir, "output")
        os.makedirs(out_dir)

        with open(members_file, "w") as f:
            f.write(scenario["members_csv"])
        with open(bank_file, "w") as f:
            f.write(scenario["bank_csv"])

        result = subprocess.run(
            ["bash", "run.sh", members_file, bank_file, out_dir],
            capture_output=True, text=True,
            cwd=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".."),
        )

        assert result.returncode == 0, f"run.sh failed with code {result.returncode}: {result.stderr}"

        owed_file = os.path.join(out_dir, "owed.csv")
        assert os.path.exists(owed_file), f"owed.csv not found in {out_dir}"

        with open(owed_file, "r") as f:
            reader = csv.DictReader(f)
            actual_owed = {row["member_id"]: float(row["amount"]) for row in reader}

        expected_owed = {item["member_id"]: float(item["amount"]) for item in scenario["expected_owed"]}

        assert actual_owed == expected_owed, (
            f"Expected owed: {expected_owed}, got: {actual_owed}"
        )


if __name__ == "__main__":
    test_example_files()
    print("PASS")
