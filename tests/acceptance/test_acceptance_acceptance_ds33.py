"""End-to-end acceptance test for scenario acceptance_ds33."""
import csv
import os
import subprocess
import sys
import tempfile


def test_acceptance_ds33():
    """Run the program on acceptance_ds33 data and compare owed.csv with expected_owed."""
    members_csv_content = """member_id,name,birth_date,address,email,joined,family_id,status
M001,Matteo Wälti,1964-06-28,"Rebbergstrasse 21, 5070 Frick",matteo.waelti@example.ch,2000-11-04,F01,regular
M002,Kurt Wälti,2006-02-03,"Rebbergstrasse 21, 5070 Frick",kurt.waelti@example.ch,2015-12-22,F01,student
M003,Martina Wälti,2015-01-02,"Rebbergstrasse 21, 5070 Frick",,1999-02-04,F01,regular
M004,Ivan Egger,1996-08-26,"Schulweg 18, 5079 Zeihen",ivan.egger@example.ch,2020-06-19,F02,regular
M005,Vreni Egger,2011-01-16,"Schulweg 18, 5079 Zeihen",,2022-05-16,F02,regular
M006,Leonie Egger,2015-02-22,"Schulweg 18, 5079 Zeihen",,2007-07-25,F02,regular
M007,Sara Zürcher,1988-05-16,"Kirchweg 1, 5272 Gansingen",sara.zuercher@example.ch,2003-07-17,F03,regular
M008,Simon Zürcher,2017-07-01,"Kirchweg 1, 5272 Gansingen",,2023-10-25,F03,regular
M009,Vreni Zürcher,2015-03-04,"Kirchweg 1, 5272 Gansingen",,2019-07-11,F03,regular
M010,Jasmin Zürcher,2015-10-10,"Kirchweg 1, 5272 Gansingen",,2025-03-23,F03,regular
M011,Ivan Zürcher,2003-07-14,"Kirchweg 1, 5272 Gansingen",ivan.zuercher@example.ch,2024-10-06,F03,student
M012,Anna Hofer,1999-02-19,"Mühleweg 60, 5079 Zeihen",anna.hofer@example.ch,2020-05-28,F04,regular
M013,Selina Hofer,2001-04-20,"Mühleweg 60, 5079 Zeihen",selina.hofer@example.ch,1998-04-28,F04,student
M014,Leonie Hofer,1962-10-14,"Mühleweg 60, 5079 Zeihen",leonie.hofer@example.ch,1997-02-22,F04,regular
M015,Simon Hofer,2010-03-14,"Mühleweg 60, 5079 Zeihen",,2011-11-12,F04,regular
M016,Lukas Imhof,1969-06-12,"Dorfstrasse 59, 5072 Oeschgen",lukas.imhof@example.ch,2020-09-08,F05,regular
M017,Elias Imhof,2014-01-25,"Dorfstrasse 59, 5072 Oeschgen",,1997-12-16,F05,regular
M018,Adrian Imhof,1962-08-28,"Dorfstrasse 59, 5072 Oeschgen",adrian.imhof@example.ch,2016-01-26,F05,regular
M019,Lara Schneider,1990-05-07,"Mühleweg 25, 5272 Gansingen",lara.schneider@example.ch,1999-12-11,,regular
M020,Lara Locher,1970-08-18,"Bahnhofstrasse 27, 5073 Gipf-Oberfrick",lara.locher@example.ch,2021-03-09,,regular
M021,Lukas Tanner,1983-03-12,"Dorfstrasse 6, 5073 Gipf-Oberfrick",lukas.tanner@example.ch,2018-04-01,,honorary
M022,Anna Suter,1998-05-24,"Feldstrasse 29, 5276 Wil AG",anna.suter@example.ch,2026-05-27,,regular
M023,Lukas Frey,2001-11-13,"Mühleweg 6, 5072 Oeschgen",lukas.frey@example.ch,2004-03-13,,student
M024,Eva Stalder,2019-02-28,"Bahnhofstrasse 51, 5276 Wil AG",,1996-04-22,,regular
M025,Roger Kaufmann,1981-11-14,"Rebbergstrasse 19, 5276 Wil AG",roger.kaufmann@example.ch,2026-02-28,,regular
M026,Ivan Zbinden,1999-06-25,"Feldstrasse 41, 5276 Wil AG",ivan.zbinden@example.ch,2025-07-26,,student
M027,Julia Rohner,2017-03-27,"Bahnhofstrasse 25, 5079 Zeihen",,2021-01-04,,regular
M028,Heidi Rüegg,2016-02-19,"Bahnhofstrasse 59, 5072 Oeschgen",,1998-03-17,,regular
M029,Monika Jäggi,1973-09-18,"Feldstrasse 14, 5075 Hornussen",monika.jaeggi@example.ch,2013-02-26,,regular
M030,Heidi Bieri,2012-08-10,"Rebbergstrasse 1, 5075 Hornussen",,2024-11-08,,regular
M031,Mirjam Christen,1977-05-20,"Rebbergstrasse 29, 5070 Frick",mirjam.christen@example.ch,2026-09-10,,regular
M032,Jan Graf,2015-04-18,"Kirchweg 2, 5276 Wil AG",,2006-06-23,,regular
M033,Elias Thalmann,1984-01-10,"Mühleweg 53, 5075 Hornussen",elias.thalmann@example.ch,2015-12-20,,regular
M034,Lukas Hürlimann,1995-06-11,"Rebbergstrasse 4, 5276 Wil AG",lukas.huerlimann@example.ch,2026-05-07,,regular
M035,Noemi Hug,2000-01-18,"Mühleweg 16, 5070 Frick",noemi.hug@example.ch,2011-11-12,,regular
M036,Monika Bachmann,1989-10-11,"Rebbergstrasse 6, 5079 Zeihen",monika.bachmann@example.ch,2016-02-09,,regular
M037,Eva Marti,1984-05-25,"Bahnhofstrasse 30, 5079 Zeihen",eva.marti@example.ch,1999-12-10,,regular
M038,Julia Kälin,2000-03-16,"Hauptstrasse 27, 5079 Zeihen",julia.kaelin@example.ch,2013-01-10,,student
M039,Jasmin Kunz,2002-08-25,"Bahnhofstrasse 28, 5074 Eiken",jasmin.kunz@example.ch,2000-11-28,,regular
M040,Dominik Schär,1945-05-06,"Mühleweg 31, 5079 Zeihen",dominik.schaer@example.ch,2000-06-18,,pensioner
M041,Lukas Bühler,1997-11-13,"Bahnhofstrasse 49, 5073 Gipf-Oberfrick",lukas.buehler@example.ch,1998-09-03,,regular
M042,Mirjam Ulrich,1986-01-26,"Dorfstrasse 48, 5276 Wil AG",mirjam.ulrich@example.ch,2026-10-20,,regular
M043,Mirjam Siegrist,1993-12-10,"Bahnhofstrasse 45, 5073 Gipf-Oberfrick",mirjam.siegrist@example.ch,2026-10-03,,regular
M044,Adrian Brunner,1975-02-11,"Bahnhofstrasse 14, 5073 Gipf-Oberfrick",adrian.brunner@example.ch,2021-06-24,,regular
M045,Lara Berger,1991-08-03,"Kirchweg 15, 5276 Wil AG",lara.berger@example.ch,2002-03-02,,regular
M046,Andrea Näf,1984-03-22,"Dorfstrasse 5, 5074 Eiken",andrea.naef@example.ch,2007-06-17,,regular
M047,Yannick Blaser,2006-11-20,"Schulweg 9, 5070 Frick",yannick.blaser@example.ch,1998-02-21,,student
M048,Florian Sommer,1986-06-08,"Rebbergstrasse 55, 5079 Zeihen",florian.sommer@example.ch,2026-11-13,,regular
M049,Lukas Pfister,1963-12-17,"Rebbergstrasse 36, 5075 Hornussen",lukas.pfister@example.ch,2007-03-04,,honorary
M050,Dominik Odermatt,1974-07-26,"Feldstrasse 45, 5072 Oeschgen",dominik.odermatt@example.ch,2008-08-13,,regular
"""
    bank_csv_content = """date,amount,sender,reference
2026-01-24,260.00,S. Zürcher,Familie Zürcher
2026-01-27,100.00,Eva Stalder,Mitgliedschaft
2026-02-01,40.00,Noemi Hug,Beitrag 2026
2026-02-22,50.00,Bäckerei Sonne AG,Sponsoring Trikots
2026-02-24,80.00,Florian Keller,Jahresbeitrag M038
2026-03-02,60.00,Elias Thalmann,Mitgliedschaft
2026-03-15,120.00,Monika Jäggi,Beitrag
2026-03-15,40.00,Jan Graf,Mitgliedschaft
2026-03-19,120.00,Yannick Blaser,Beitrag 2026
2026-03-26,30.00,Mirjam Ulrich,Beitrag Teil 1
2026-03-27,30.00,Julia Rohner,Jahresbeitrag
2026-03-28,120.00,Anna Suter,Beitrag
2026-04-06,130.00,Elias Imhof,Familie Imhof Rest
2026-04-08,160.00,Lara Locher,Beitrag
2026-05-04,130.00,Selina Hofer,Familie Hofer Rest
2026-05-05,40.00,Mirjam Christen,Jahresbeitrag
2026-05-17,40.00,Florian Sommer,Mitgliedschaft
2026-05-19,130.00,Lara Schneider,Mitgliedschaft
2026-05-22,80.00,Jasmin Huber,Beitrag 2026 M023
2026-05-23,130.00,Lukas Hürlimann,Jahresbeitrag
2026-06-01,40.00,Ivan Zbinden,Beitrag Teil 1
2026-06-18,120.00,Samuel Meyer,Mitgliederbeitrag M046
2026-06-20,130.00,Anna Hofer,Familie Hofer Teil 1
2026-06-25,130.00,Lukas Imhof,Familie Imhof Teil 1
2026-07-20,40.00,Roger Kaufmann,Beitrag 2026
2026-08-06,140.00,Lara Berger,Mitgliedschaft
2026-09-21,120.00,Dominik Odermatt,Jahresbeitrag
2026-09-23,30.00,Mirjam Ulrich,Beitrag Teil 2
2026-10-01,60.00,Heidi Bieri,Mitgliedschaft
2026-10-01,25.00,K. Oberholzer,Spende
2026-10-04,160.00,Monika Bachmann,Beitrag 2026
2026-10-06,30.00,Mirjam Siegrist,Beitrag
2026-10-22,80.00,Dominik Schär,Mitgliederbeitrag
2026-11-01,40.00,Ivan Zbinden,Beitrag Teil 2
"""
    expected_owed = [{'member_id': 'M001', 'amount': 120.0}, {'member_id': 'M002', 'amount': 80.0}, {'member_id': 'M003', 'amount': 60.0}, {'member_id': 'M004', 'amount': 120.0}, {'member_id': 'M005', 'amount': 60.0}, {'member_id': 'M006', 'amount': 60.0}, {'member_id': 'M025', 'amount': 80.0}, {'member_id': 'M027', 'amount': 30.0}, {'member_id': 'M028', 'amount': 60.0}, {'member_id': 'M031', 'amount': 20.0}, {'member_id': 'M032', 'amount': 20.0}, {'member_id': 'M033', 'amount': 60.0}, {'member_id': 'M035', 'amount': 80.0}, {'member_id': 'M037', 'amount': 120.0}, {'member_id': 'M039', 'amount': 120.0}, {'member_id': 'M041', 'amount': 120.0}, {'member_id': 'M043', 'amount': 30.0}, {'member_id': 'M044', 'amount': 120.0}, {'member_id': 'M048', 'amount': 20.0}]

    with tempfile.TemporaryDirectory() as tmp_out:
        members_path = os.path.join(tmp_out, 'members.csv')
        with open(members_path, 'w') as f:
            f.write(members_csv_content)

        bank_path = os.path.join(tmp_out, 'bank.csv')
        with open(bank_path, 'w') as f:
            f.write(bank_csv_content)

        result = subprocess.run(
            ['bash', 'run.sh', members_path, bank_path, tmp_out],
            capture_output=True, text=True, timeout=120
        )
        assert result.returncode == 0, "run.sh failed: " + result.stderr

        expected = {}
        for item in expected_owed:
            expected[item["member_id"]] = float(item["amount"])

        owed_path = os.path.join(tmp_out, 'owed.csv')
        assert os.path.exists(owed_path), "owed.csv was not created"

        actual = {}
        with open(owed_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                actual[row['member_id'].strip()] = float(row['amount'].strip())

        all_keys = sorted(set(expected.keys()) | set(actual.keys()))
        errors = []
        for key in all_keys:
            exp_val = expected.get(key, 0.0)
            act_val = actual.get(key, 0.0)
            if abs(exp_val - act_val) >= 0.005:
                errors.append("  %s: expected %.2f, got %.2f" % (key, exp_val, act_val))

        assert not errors, "owed.csv mismatch for acceptance_ds33:\n" + "\n".join(errors)


if __name__ == "__main__":
    test_acceptance_ds33()
    print("PASS: test_acceptance")
