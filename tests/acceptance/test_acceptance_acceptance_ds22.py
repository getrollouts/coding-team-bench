"""End-to-end acceptance test for scenario acceptance_ds22."""
import csv
import os
import subprocess
import sys
import tempfile


def test_acceptance_ds22():
    """Run the program on acceptance_ds22 data and compare owed.csv with expected_owed."""
    members_csv_content = """member_id,name,birth_date,address,email,joined,family_id,status
M001,Heidi Bühler,1987-11-06,"Bahnhofstrasse 28, 5070 Frick",heidi.buehler@example.ch,2004-09-14,F01,regular
M002,Noemi Bühler,2004-10-01,"Bahnhofstrasse 28, 5070 Frick",noemi.buehler@example.ch,2004-10-12,F01,student
M003,Andrea Bühler,1997-09-17,"Bahnhofstrasse 28, 5070 Frick",andrea.buehler@example.ch,2004-10-20,F01,regular
M004,Monika Hug,1987-01-27,"Schulweg 49, 5276 Wil AG",monika.hug@example.ch,1998-07-25,F02,regular
M005,Tanja Hug,1977-07-01,"Schulweg 49, 5276 Wil AG",tanja.hug@example.ch,2025-04-17,F02,regular
M006,Tanja Bachmann,1974-08-02,"Hauptstrasse 30, 5074 Eiken",tanja.bachmann@example.ch,2024-06-21,F03,regular
M007,Reto Bachmann,2003-12-07,"Hauptstrasse 30, 5074 Eiken",reto.bachmann@example.ch,1997-09-05,F03,regular
M008,Florian Bachmann,2010-04-14,"Hauptstrasse 30, 5074 Eiken",,2015-12-04,F03,regular
M009,Samuel Zbinden,1992-08-24,"Hauptstrasse 53, 5073 Gipf-Oberfrick",samuel.zbinden@example.ch,2004-11-24,F04,regular
M010,Luca Zbinden,2015-02-27,"Hauptstrasse 53, 5073 Gipf-Oberfrick",,1997-11-23,F04,regular
M011,Eva Zbinden,1969-01-06,"Hauptstrasse 53, 5073 Gipf-Oberfrick",eva.zbinden@example.ch,2020-10-09,F04,regular
M012,Elias Zbinden,1999-06-04,"Hauptstrasse 53, 5073 Gipf-Oberfrick",elias.zbinden@example.ch,2011-06-21,F04,student
M013,Mirjam Rüegg,1966-03-01,"Bahnhofstrasse 41, 5276 Wil AG",mirjam.rueegg@example.ch,2003-08-28,F05,regular
M014,Tanja Rüegg,2017-10-07,"Bahnhofstrasse 41, 5276 Wil AG",,2003-02-19,F05,regular
M015,Jan Rüegg,2018-03-02,"Bahnhofstrasse 41, 5276 Wil AG",,2007-06-04,F05,regular
M016,Adrian Rüegg,2001-01-07,"Bahnhofstrasse 41, 5276 Wil AG",adrian.rueegg@example.ch,2002-07-27,F05,regular
M017,Petra Rüegg,2004-01-25,"Bahnhofstrasse 41, 5276 Wil AG",petra.rueegg@example.ch,2001-08-21,F05,student
M018,Dominik Frey,1982-01-01,"Schulweg 30, 5075 Hornussen",dominik.frey@example.ch,2000-03-21,F06,regular
M019,Nina Frey,2014-01-28,"Schulweg 30, 5075 Hornussen",,2010-03-20,F06,regular
M020,Ursula Frey,1979-01-07,"Schulweg 30, 5075 Hornussen",ursula.frey@example.ch,2010-12-01,F06,regular
M021,Tanja Brunner,2002-02-06,"Feldstrasse 55, 5074 Eiken",tanja.brunner@example.ch,2017-07-20,F07,regular
M022,Florian Brunner,2003-05-28,"Feldstrasse 55, 5074 Eiken",florian.brunner@example.ch,2022-10-18,F07,student
M023,Noemi Brunner,2013-05-09,"Feldstrasse 55, 5074 Eiken",,2022-09-09,F07,regular
M024,Anna Brunner,1994-08-23,"Feldstrasse 55, 5074 Eiken",anna.brunner@example.ch,2011-03-12,F07,regular
M025,Florian Lüthi,1972-02-02,"Hauptstrasse 25, 5074 Eiken",florian.luethi@example.ch,2001-08-13,,regular
M026,Fabian Blaser,2000-01-17,"Kirchweg 36, 5079 Zeihen",fabian.blaser@example.ch,1996-09-17,,regular
M027,David Hofer,2012-05-17,"Hauptstrasse 7, 5072 Oeschgen",,1998-09-22,,regular
M028,Ben Imhof,2001-09-21,"Mühleweg 21, 5070 Frick",ben.imhof@example.ch,2024-07-19,,student
M029,David Berger,1981-01-11,"Hauptstrasse 60, 5079 Zeihen",david.berger@example.ch,1995-04-08,,regular
M030,Leonie Kaufmann,1951-03-27,"Rebbergstrasse 27, 5276 Wil AG",leonie.kaufmann@example.ch,2024-03-06,,pensioner
M031,Yannick Rohner,2018-09-07,"Dorfstrasse 30, 5075 Hornussen",,2026-02-20,,regular
M032,David Pfister,1943-09-16,"Rebbergstrasse 16, 5073 Gipf-Oberfrick",david.pfister@example.ch,2012-03-15,,pensioner
M033,Florian Wälti,2020-10-15,"Kirchweg 25, 5073 Gipf-Oberfrick",,2026-04-03,,regular
M034,Monika Thalmann,2010-02-04,"Mühleweg 14, 5075 Hornussen",,2007-11-15,,regular
M035,Dominik Jäggi,1958-05-18,"Bahnhofstrasse 2, 5073 Gipf-Oberfrick",dominik.jaeggi@example.ch,2001-10-16,,pensioner
M036,Kurt Zaugg,2004-11-15,"Feldstrasse 36, 5073 Gipf-Oberfrick",kurt.zaugg@example.ch,2024-06-24,,student
M037,Pascal Christen,1980-10-02,"Kirchweg 42, 5075 Hornussen",pascal.christen@example.ch,2003-04-26,,regular
M038,Tanja Graf,1969-10-24,"Feldstrasse 52, 5079 Zeihen",tanja.graf@example.ch,2026-05-08,,regular
M039,Sara Bolliger,2000-11-17,"Rebbergstrasse 42, 5072 Oeschgen",sara.bolliger@example.ch,1999-12-05,,student
M040,Yannick Studer,1972-08-26,"Rebbergstrasse 1, 5070 Frick",yannick.studer@example.ch,2026-02-04,,regular
M041,Julia Stalder,2011-08-06,"Hauptstrasse 17, 5079 Zeihen",,2000-09-20,,regular
M042,Petra Schneider,1947-03-24,"Feldstrasse 21, 5079 Zeihen",petra.schneider@example.ch,2003-11-15,,honorary
M043,Nina Hürlimann,2002-06-14,"Dorfstrasse 53, 5276 Wil AG",nina.huerlimann@example.ch,2026-07-12,,regular
M044,Sara Marti,1971-12-11,"Mühleweg 40, 5075 Hornussen",sara.marti@example.ch,2026-10-09,,regular
M045,Tanja Sommer,1962-08-22,"Hauptstrasse 11, 5272 Gansingen",tanja.sommer@example.ch,2023-01-23,,regular
M046,Leonie Egger,2011-10-18,"Schulweg 14, 5075 Hornussen",,2026-11-01,,regular
M047,Jan Kälin,1982-07-27,"Dorfstrasse 30, 5074 Eiken",jan.kaelin@example.ch,2026-03-21,,regular
M048,Jan Schär,2005-11-09,"Kirchweg 17, 5276 Wil AG",jan.schaer@example.ch,2026-01-01,,student
M049,Marco Näf,2001-03-07,"Hauptstrasse 36, 5272 Gansingen",marco.naef@example.ch,2018-05-12,,student
M050,Yannick Gerber,2018-10-17,"Dorfstrasse 52, 5272 Gansingen",,2026-03-25,,regular
M051,Marco Bieri,1993-02-18,"Dorfstrasse 55, 5070 Frick",marco.bieri@example.ch,2026-08-24,,honorary
M052,Heidi Ulrich,2020-04-26,"Bahnhofstrasse 10, 5075 Hornussen",,2026-08-12,,regular
M053,Tanja Kunz,1969-05-08,"Bahnhofstrasse 17, 5073 Gipf-Oberfrick",tanja.kunz@example.ch,2008-02-25,,regular
M054,Ben Wenger,1987-09-08,"Hauptstrasse 43, 5075 Hornussen",ben.wenger@example.ch,2006-12-09,,regular
M055,Noemi Baumgartner,1998-10-16,"Bahnhofstrasse 5, 5074 Eiken",noemi.baumgartner@example.ch,2026-02-11,,student
M056,Anna Wyss,1991-07-17,"Dorfstrasse 44, 5272 Gansingen",anna.wyss@example.ch,1998-07-03,,regular
M057,Chiara Siegrist,1972-02-02,"Rebbergstrasse 3, 5079 Zeihen",chiara.siegrist@example.ch,2019-04-06,,regular
"""
    bank_csv_content = """date,amount,sender,reference
2026-01-03,60.00,Nina Hürlmiann,Beitrag
2026-01-06,150.00,Twint Sammelzahlung,Kuchenstand
2026-02-09,60.00,David Hofer,Jahresbeitrag
2026-02-16,130.00,David Berger,Beitrag 2026
2026-02-24,30.00,Leonie Egger,Mitgliederbeitrag
2026-03-04,130.00,Florian Brunner,Familie Brunner Rest
2026-03-13,60.00,Anna Wyss,Beitrag Teil 2
2026-03-17,70.00,Sara Marti,Beitrag
2026-04-02,60.00,Ben Wenger,Beitrag Teil 2
2026-04-10,60.00,Ben Wenger,Beitrag Teil 1
2026-04-18,60.00,Jan Kälin,Beitrag
2026-04-23,100.00,Leonie Kaufmann,Mitgliederbeitrag
2026-05-06,60.00,Yannick Gerber,Jahresbeitrag
2026-05-20,240.00,M. Hug,Mitgliederbeitrag Familie Hug
2026-05-26,80.00,Martina Keller,Beitrag 2026 M039
2026-05-27,120.00,Blaser Fabian,Jahresbeitrag
2026-06-16,90.00,Kurt Zaugg,Mitgliedschaft
2026-06-20,120.00,Tanja Kunz,Mitgliedschaft
2026-07-12,15.00,Heidi Ulrich,Mitgliedschaft
2026-07-14,40.00,Dominik Jäggi,Beitrag 2026
2026-07-18,40.00,Ben Imhof,Beitrag 2026
2026-08-03,80.00,Tanja Meyer,Mitgliederbeitrag M032
2026-08-07,120.00,Studer Yannick,Beitrag 2026
2026-08-07,50.00,Raiffeisen,Zins 2026
2026-08-20,260.00,Dominik Frey,Mitgliederbeitrag Familie Frey
2026-08-20,30.00,Monika Thalmann,Beitrag Teil 2
2026-09-10,30.00,Monika Thalmann,Beitrag Teil 1
2026-09-10,120.00,Sara Meyer,Jahresbeitrag M045
2026-09-12,130.00,Noemi Bühler,Familie Bühler Rest
2026-09-13,260.00,Samuel Zbinden,Mitgliederbeitrag Familie Zbinden
2026-09-17,130.00,Heidi Bühler,Familie Bühler Teil 1
2026-09-24,80.00,Jan Schär,Beitrag 2026
2026-09-27,260.00,Mirjam Rüegg,Beiträge Fam. Rüegg 2026
2026-10-04,60.00,Pascal Christen,Jahresbeitrag
2026-10-22,260.00,T. Bachmann,Familie Bachmann
2026-10-22,60.00,Anna Wyss,Beitrag Teil 1
2026-10-24,20.00,Florian Lüthi,Mitgliedschaft
2026-10-25,130.00,Tanja Brunner,Familie Brunner Teil 1
2026-11-03,80.00,Noemi Baumgartner,Beitrag 2026
2026-11-09,60.00,Fabian Huber,Beitrag M033
2026-11-12,60.00,Tanja Graf,Mitgliederbeitrag
2026-11-16,40.00,Yannick Rohner,Mitgliedschaft
2026-11-24,120.00,C. Siegrst,Mitgliedschaft
"""
    expected_owed = [{'member_id': 'M025', 'amount': 100.0}, {'member_id': 'M028', 'amount': 40.0}, {'member_id': 'M031', 'amount': 20.0}, {'member_id': 'M035', 'amount': 40.0}, {'member_id': 'M037', 'amount': 60.0}, {'member_id': 'M038', 'amount': 60.0}, {'member_id': 'M041', 'amount': 60.0}, {'member_id': 'M047', 'amount': 60.0}, {'member_id': 'M049', 'amount': 80.0}, {'member_id': 'M052', 'amount': 15.0}]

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

        assert not errors, "owed.csv mismatch for acceptance_ds22:\n" + "\n".join(errors)


if __name__ == "__main__":
    test_acceptance_ds22()
    print("PASS: test_acceptance")
