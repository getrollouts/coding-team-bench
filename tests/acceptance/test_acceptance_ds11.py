"""Acceptance test for scenario: acceptance_ds11 - all rules and special cases."""
import csv
import io
import os
import subprocess
import tempfile
import shutil

def run_test():
    members_csv = """member_id,name,birth_date,address,email,joined,family_id,status
M001,Dominik Rüegg,1976-09-10,"Kirchweg 41, 5075 Hornussen",dominik.rueegg@example.ch,2017-05-11,F01,regular
M002,Heidi Rüegg,1968-07-04,"Kirchweg 41, 5075 Hornussen",heidi.rueegg@example.ch,1995-02-19,F01,regular
M003,Matteo Rüegg,1999-01-28,"Kirchweg 41, 5075 Hornussen",matteo.rueegg@example.ch,2022-05-13,F01,student
M004,Simon Rüegg,2013-01-16,"Kirchweg 41, 5075 Hornussen",,2016-01-07,F01,regular
M005,Dominik Vogel,1969-03-08,"Schulweg 46, 5276 Wil AG",dominik.vogel@example.ch,2005-01-14,F02,regular
M006,Florian Vogel,1965-08-26,"Schulweg 46, 5276 Wil AG",florian.vogel@example.ch,2017-02-01,F02,regular
M007,Simon Vogel,2018-04-15,"Schulweg 46, 5276 Wil AG",,2010-03-22,F02,regular
M008,Marco Vogel,2012-07-21,"Schulweg 46, 5276 Wil AG",,2011-04-24,F02,regular
M009,Elias Schär,2000-11-19,"Schulweg 8, 5276 Wil AG",elias.schaer@example.ch,2000-07-28,F03,regular
M010,Marco Schär,2013-08-09,"Schulweg 8, 5276 Wil AG",,1998-01-05,F03,regular
M011,Lukas Schär,1980-07-03,"Schulweg 8, 5276 Wil AG",lukas.schaer@example.ch,1995-10-11,F03,regular
M012,Adrian Schär,2001-01-20,"Schulweg 8, 5276 Wil AG",adrian.schaer@example.ch,1997-02-07,F03,student
M013,Ursula Zaugg,1981-04-27,"Mühleweg 24, 5272 Gansingen",ursula.zaugg@example.ch,2000-11-05,F04,regular
M014,Eva Zaugg,2001-03-24,"Mühleweg 24, 5272 Gansingen",eva.zaugg@example.ch,2014-04-24,F04,student
M015,Martina Zaugg,2020-07-16,"Mühleweg 24, 5272 Gansingen",,2015-09-07,F04,regular
M016,Sara Stalder,1987-05-14,"Hauptstrasse 27, 5070 Frick",sara.stalder@example.ch,2025-05-08,F05,regular
M017,Andrea Stalder,1980-09-06,"Hauptstrasse 27, 5070 Frick",andrea.stalder@example.ch,2021-10-16,F05,regular
M018,Adrian Wenger,1965-01-06,"Hauptstrasse 9, 5074 Eiken",adrian.wenger@example.ch,2008-08-08,F06,regular
M019,Lukas Wenger,2000-02-12,"Hauptstrasse 9, 5074 Eiken",lukas.wenger@example.ch,2004-06-17,F06,student
M020,Nina Wenger,2004-12-23,"Hauptstrasse 9, 5074 Eiken",nina.wenger@example.ch,1999-08-11,F06,regular
M021,Dominik Wenger,2019-01-01,"Hauptstrasse 9, 5074 Eiken",,2011-10-05,F06,regular
M022,Leonie Gerber,1996-06-24,"Feldstrasse 59, 5079 Zeihen",leonie.gerber@example.ch,1997-02-15,F07,regular
M023,Nina Gerber,2012-06-12,"Feldstrasse 59, 5079 Zeihen",,1996-12-24,F07,regular
M024,Marco Gerber,1966-07-26,"Feldstrasse 59, 5079 Zeihen",marco.gerber@example.ch,1997-11-16,F07,regular
M025,Chiara Gerber,2010-10-22,"Feldstrasse 59, 5079 Zeihen",,1995-08-19,F07,regular
M026,Eva Gerber,1998-10-03,"Feldstrasse 59, 5079 Zeihen",eva.gerber@example.ch,2007-07-19,F07,student
M027,Martina Frey,1957-02-17,"Feldstrasse 29, 5272 Gansingen",martina.frey@example.ch,2008-12-11,,honorary
M028,Leonie Siegrist,1993-10-22,"Dorfstrasse 15, 5072 Oeschgen",leonie.siegrist@example.ch,2026-11-03,,regular
M029,Fabian Schneider,1983-11-15,"Kirchweg 34, 5073 Gipf-Oberfrick",fabian.schneider@example.ch,1995-06-10,,regular
M030,Noemi Zürcher,1974-04-13,"Kirchweg 41, 5276 Wil AG",noemi.zuercher@example.ch,2026-04-22,,honorary
M031,Samuel Bolliger,1999-05-27,"Mühleweg 54, 5070 Frick",samuel.bolliger@example.ch,2001-03-05,,student
M032,Luca Studer,1959-08-11,"Feldstrasse 44, 5079 Zeihen",luca.studer@example.ch,2001-07-13,,pensioner
M033,Dominik Kälin,1960-03-13,"Mühleweg 20, 5070 Frick",dominik.kaelin@example.ch,1996-11-23,,honorary
M034,Fabian Christen,1990-02-21,"Dorfstrasse 41, 5072 Oeschgen",fabian.christen@example.ch,2026-09-08,,honorary
M035,Mirjam Blaser,1978-03-23,"Kirchweg 53, 5272 Gansingen",mirjam.blaser@example.ch,2006-02-22,,regular
M036,Tanja Baumgartner,1942-07-24,"Bahnhofstrasse 26, 5074 Eiken",tanja.baumgartner@example.ch,2000-04-09,,pensioner
M037,Martina Tanner,2020-04-04,"Mühleweg 30, 5079 Zeihen",,2001-11-01,,regular
M038,Adrian Locher,1967-05-18,"Kirchweg 58, 5276 Wil AG",adrian.locher@example.ch,2015-12-04,,regular
M039,Lukas Hofer,1964-08-11,"Mühleweg 33, 5072 Oeschgen",lukas.hofer@example.ch,2003-12-28,,regular
M040,Nina Kaufmann,1973-09-11,"Schulweg 52, 5070 Frick",nina.kaufmann@example.ch,2010-01-07,,regular
M041,Luca Marti,1999-12-03,"Feldstrasse 57, 5272 Gansingen",luca.marti@example.ch,2010-03-17,,regular
M042,Matteo Wyss,1981-11-13,"Bahnhofstrasse 34, 5075 Hornussen",matteo.wyss@example.ch,2012-05-27,,regular
M043,Fabian Pfister,1974-07-18,"Rebbergstrasse 37, 5272 Gansingen",fabian.pfister@example.ch,2014-04-10,,regular
M044,Kurt Zbinden,1945-02-18,"Hauptstrasse 32, 5072 Oeschgen",kurt.zbinden@example.ch,2012-01-17,,honorary
M045,Pascal Näf,1983-07-27,"Feldstrasse 32, 5073 Gipf-Oberfrick",pascal.naef@example.ch,2020-07-09,,honorary
M046,Mirjam Ammann,1978-03-23,"Schulweg 40, 5070 Frick",mirjam.ammann@example.ch,2011-06-04,,regular
M047,Selina Hürlimann,1982-12-12,"Dorfstrasse 44, 5075 Hornussen",selina.huerlimann@example.ch,2026-08-05,,regular
M048,Jan Sommer,2006-07-01,"Rebbergstrasse 46, 5074 Eiken",jan.sommer@example.ch,2010-12-19,,student
M049,Petra Bachmann,2018-04-28,"Kirchweg 56, 5074 Eiken",,2011-10-06,,regular
M050,Tanja Jäggi,1974-04-25,"Bahnhofstrasse 21, 5079 Zeihen",tanja.jaeggi@example.ch,1999-04-24,,regular
M051,Simon Wälti,1989-07-18,"Rebbergstrasse 25, 5072 Oeschgen",simon.waelti@example.ch,1999-04-05,,regular
M052,Lukas Brunner,1985-02-23,"Hauptstrasse 13, 5079 Zeihen",lukas.brunner@example.ch,2026-10-21,,regular
M053,Mirjam Suter,1963-01-25,"Hauptstrasse 31, 5072 Oeschgen",mirjam.suter@example.ch,2011-11-27,,honorary
M054,Mirjam Kunz,1973-03-10,"Bahnhofstrasse 8, 5074 Eiken",mirjam.kunz@example.ch,2013-08-05,,regular
M055,Ivan Thalmann,1982-07-15,"Hauptstrasse 49, 5072 Oeschgen",ivan.thalmann@example.ch,2026-07-05,,regular"""

    bank_csv = """date,amount,sender,reference
2026-01-11,60.00,Mirjam Kunz,Beitrag Teil 1
2026-01-12,120.00,Ben Keller,Beitrag 2026 M035
2026-01-13,60.00,Mirjam Ammann,Beitrag Teil 1
2026-01-20,80.00,Sammelkonto Turnfest,Getränkeverkauf
2026-01-28,260.00,D. Vogel,Familie Vogel
2026-02-17,240.00,S. Stalder,Familie Stalder
2026-03-13,60.00,Mirjam Ammann,Beitrag Teil 2
2026-03-27,140.00,Fabian Schneider,Beitrag 2026
2026-03-27,35.00,Bäckerei Sonne AG,Sponsoring Trikots
2026-03-28,60.00,Samuel Huber,Beitrag M047
2026-04-09,60.00,Nina Kaufmann,Beitrag Teil 1
2026-04-14,30.00,Ivan Thalmann,Beitrag Teil 2
2026-04-21,120.00,Martina Keller,Mitgliederbeitrag M041
2026-05-11,120.00,Matteo Wyss,Beitrag
2026-05-18,120.00,Jasmin Huber,Jahresbeitrag M050
2026-06-03,30.00,Ivan Thalmann,Beitrag Teil 1
2026-06-24,260.00,Elias Schär,Mitgliederbeitrag Familie Schär
2026-06-25,40.00,Samuel Bolliger,Mitgliedschaft
2026-06-26,260.00,L. Gerber,Mitgliederbeitrag Familie Gerber
2026-07-02,60.00,Mirjam Kunz,Beitrag Teil 2
2026-07-07,100.00,Dominik Rüegg,Familie Rüegg Teil 1
2026-07-07,120.00,Luca Studer,Beitrag 2026
2026-07-10,40.00,Jan Sommer,Beitrag Teil 2
2026-07-16,40.00,Jan Sommer,Beitrag Teil 1
2026-07-17,120.00,Samuel Huber,Beitrag 2026 M038
2026-07-17,120.00,Ursula Keller,Mitgliedschaft M043
2026-07-19,60.00,Martina Tanner,Beitrag 2026
2026-07-19,130.00,Lukas Hofer,Mitgliederbeitrag
2026-08-13,60.00,Nina Kaufmann,Beitrag Teil 2
2026-09-04,80.00,K. Oberholzer,Spende
2026-10-02,100.00,Lukas Brunner,Beitrag 2026
2026-10-10,60.00,Yannick Huber,Jahresbeitrag M049
2026-10-12,160.00,Heidi Rüegg,Familie Rüegg Rest
2026-10-20,160.00,Lukas Wenger,Familie Wenger Rest
2026-10-23,25.00,Gemeinde Frick,Beitrag Jugendförderung
2026-11-10,80.00,Tanja Baumgartner,Jahresbeitrag
2026-11-13,100.00,Adrian Wenger,Familie Wenger Teil 1"""

    expected_owed = {
        "M013": 120.0,
        "M014": 80.0,
        "M015": 60.0,
        "M028": 60.0,
        "M031": 40.0,
        "M051": 120.0,
    }

    # Write input files to a temp directory
    tmpdir = tempfile.mkdtemp()
    try:
        members_path = os.path.join(tmpdir, "members.csv")
        bank_path = os.path.join(tmpdir, "bank.csv")
        out_dir = os.path.join(tmpdir, "output")
        os.makedirs(out_dir)

        with open(members_path, "w", encoding="utf-8") as f:
            f.write(members_csv)
        with open(bank_path, "w", encoding="utf-8") as f:
            f.write(bank_csv)

        # Run the program
        result = subprocess.run(
            ["bash", "run.sh", members_path, bank_path, out_dir],
            capture_output=True, text=True, timeout=120
        )

        assert result.returncode == 0, f"run.sh failed with exit code {result.returncode}: {result.stderr}"

        # Read the output owed.csv
        owed_path = os.path.join(out_dir, "owed.csv")
        assert os.path.exists(owed_path), "owed.csv was not created"

        with open(owed_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            got = {}
            for row in reader:
                got[row["member_id"]] = float(row["amount"])

        # Compare with expected
        all_keys = set(list(expected_owed.keys()) + list(got.keys()))
        for key in all_keys:
            exp_val = expected_owed.get(key, 0.0)
            got_val = got.get(key, 0.0)
            assert abs(exp_val - got_val) < 0.005, f"{key}: expected {exp_val:.2f}, got {got_val:.2f}"

        # Verify no extra members in got
        for key in got:
            assert key in expected_owed, f"Unexpected member {key} in output"

    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def test_ds11():
    """End-to-end test for acceptance_ds11 scenario."""
    run_test()


if __name__ == "__main__":
    test_ds11()
    print("PASS: acceptance_ds11")
