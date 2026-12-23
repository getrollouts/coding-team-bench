"""Acceptance tests for all scenarios in scenarios.json.

Each scenario from scenarios.json gets one end-to-end test.
"""
import csv
import os
import subprocess
import tempfile


# Scenarios data embedded from scenarios.json
SCENARIOS = [
    {
        "name": "example_data",
        "members_csv": "member_id,name,birth_date,address,email,joined,family_id,status\n" +
            "M001,Anna Huber,1984-03-12,\"Dorfstrasse 4, 5079 Zeihen\",anna.huber@example.ch,2015-02-01,F01,regular\n" +
            "M002,Thomas Huber,1982-07-30,\"Dorfstrasse 4, 5079 Zeihen\",t.huber@example.ch,2015-02-01,F01,regular\n" +
            "M003,Lea Huber,2012-05-09,\"Dorfstrasse 4, 5079 Zeihen\",,2018-03-15,F01,regular\n" +
            "M004,Nico Huber,2015-11-21,\"Dorfstrasse 4, 5079 Zeihen\",,2021-04-01,F01,regular\n" +
            "M005,Marco Bianchi,1990-01-17,\"Bahnhofstrasse 12, 5070 Frick\",marco.bianchi@example.ch,2019-08-20,,regular\n" +
            "M006,Sandra Meier,1957-09-02,\"Hauptstrasse 33, 5070 Frick\",,2003-01-01,,pensioner\n" +
            "M007,Jonas Keller,2003-04-25,\"Schulweg 7, 5072 Oeschgen\",jonas.k@example.ch,2022-09-01,,student\n" +
            "M008,Ruth Brunner,1948-12-11,\"Lindenweg 2, 5070 Frick\",,1975-05-01,,honorary\n" +
            "M009,Laura Steiner,2009-02-14,\"Rebbergstrasse 9, 5073 Gipf-Oberfrick\",,2024-03-01,F02,regular\n" +
            "M010,Patrick Steiner,1976-10-19,\"Rebbergstrasse 9, 5073 Gipf-Oberfrick\",p.steiner@example.ch,2024-03-01,F02,regular\n" +
            "M011,Beat Frei,1979-06-06,\"M\u00fchleweg 15, 5074 Eiken\",beat.frei@example.ch,2026-08-15,,regular\n" +
            "M012,Claudia M\u00fcller,1988-10-03,\"Sonnenrain 1, 5070 Frick\",claudia.mueller@example.ch,2017-01-10,,regular\n" +
            "M013,Stefan M\u00fcller,1993-02-27,\"Feldstrasse 21, 5075 Hornussen\",stefan.m@example.ch,2020-05-05,,regular\n" +
            "M014,Fabienne Schmid,2001-08-08,\"Kirchgasse 3, 5070 Frick\",fabienne.schmid@example.ch,2023-02-01,,student\n" +
            "M015,Urs Weber,1955-04-30,\"Bergstrasse 40, 5079 Zeihen\",,1990-03-01,,pensioner\n" +
            "M016,Mia Weber,2008-12-31,\"Ahornweg 8, 5070 Frick\",mia.weber@example.ch,2022-01-15,,regular\n" +
            "M017,Daniel Graf,1985-05-16,\"Gartenstrasse 6, 5072 Oeschgen\",daniel.graf@example.ch,2026-07-01,,regular\n" +
            "M018,Elena Rossi,1995-12-02,\"Bahnhofplatz 2, 5070 Frick\",elena.rossi@example.ch,2021-06-01,,regular\n" +
            "M019,Kevin Baumann,2010-03-03,\"Wiesenweg 11, 5074 Eiken\",,2026-06-30,,regular\n" +
            "M020,Peter Zimmermann,1972-01-08,\"Obere Gasse 5, 5075 Hornussen\",peter.z@example.ch,2011-04-01,F03,regular\n" +
            "M021,Sabine Zimmermann,1974-09-25,\"Obere Gasse 5, 5075 Hornussen\",sabine.z@example.ch,2011-04-01,F03,regular\n" +
            "M022,Tim Zimmermann,2006-08-01,\"Obere Gasse 5, 5075 Hornussen\",tim.z@example.ch,2014-04-01,F03,student\n" +
            "M023,Hans Fischer,1944-07-14,\"Rosenweg 1, 5070 Frick\",,1968-01-01,,honorary\n" +
            "M024,Nadine Lehmann,1991-11-11,\"Talstrasse 18, 5073 Gipf-Oberfrick\",nadine.lehmann@example.ch,2018-09-01,,regular\n",
        "bank_csv": "date,amount,sender,reference\n" +
            "2026-01-15,260.00,Thomas Huber,Mitgliederbeitrag Familie Huber 2026\n" +
            "2026-01-20,120.00,Marco Bianchi,Beitrag 2026 M005\n" +
            "2026-02-03,80.00,S. Meier,Jahresbeitrag\n" +
            "2026-02-10,40.00,Jonas Keller,Beitrag Teil 1\n" +
            "2026-02-14,180.00,P. Steiner,Familie Steiner\n" +
            "2026-03-01,120.00,Claudia Mueller,Mitgliederbeitrag\n" +
            "2026-03-05,150.00,Elena Rossi,Beitrag 2026\n" +
            "2026-03-10,40.00,Jonas Keller,Beitrag Teil 2\n" +
            "2026-03-22,60.00,Fabienne Schmidt,M014 Beitrag\n" +
            "2026-04-02,80.00,Hr. Weber,Beitrag Urs\n" +
            "2026-04-18,50.00,R. Kunz,Spende Grillfest\n" +
            "2026-05-07,120.00,N. Lehmann,Mitgliedschaft\n" +
            "2026-06-12,60.00,Baumann Kevin,Beitrag\n" +
            "2026-09-01,60.00,Beat Frei,Beitrag 2026\n" +
            "2026-09-14,35.00,Sammelkonto Kuchenverkauf,Kuchenstand Dorffest\n" +
            "2026-10-02,100.00,Zimmermann,Familie Zimmermann Teilzahlung\n" +
            "2026-11-03,100.00,Sabine Zimmermann,Rest Familie\n",
        "expected_owed": [
            {"member_id": "M013", "amount": 120},
            {"member_id": "M014", "amount": 20},
            {"member_id": "M016", "amount": 120},
            {"member_id": "M017", "amount": 60},
            {"member_id": "M020", "amount": 53.33},
            {"member_id": "M021", "amount": 53.33},
            {"member_id": "M022", "amount": 53.33},
        ],
    },
    {
        "name": "honorary_members_no_fee",
        "members_csv": "member_id,name,birth_date,address,email,joined,family_id,status\n" +
            "M001,Anna Huber,1984-03-12,123 Main St,anna@example.ch,2015-02-01,,regular\n" +
            "M002,Hans M\u00fcller,1945-05-15,456 Oak St,,1970-01-01,,honorary\n" +
            "M003,Child Example,2015-06-01,789 Pine St,,2020-01-01,,regular\n",
        "bank_csv": "date,amount,sender,reference\n" +
            "2026-01-15,120.00,Anna Huber,Beitrag\n" +
            "2026-01-20,60.00,Child Example,Beitrag\n" +
            "2026-02-01,120.00,Hans M\u00fcller,Beitrag f\u00fcr Ehrenmitglied\n",
        "expected_owed": [
            {"member_id": "M001", "amount": 0},
            {"member_id": "M002", "amount": 0},
            {"member_id": "M003", "amount": 0},
        ],
    },
    {
        "name": "family_cap_max",
        "members_csv": "member_id,name,birth_date,address,email,joined,family_id,status\n" +
            "M001,Parent One,1980-01-01,123 Main St,one@example.ch,2010-01-01,F01,regular\n" +
            "M002,Parent Two,1982-02-02,123 Main St,two@example.ch,2010-01-01,F01,regular\n" +
            "M003,Child One,2010-05-05,123 Main St,,2015-01-01,F01,regular\n" +
            "M004,Child Two,2012-07-07,123 Main St,,2016-01-01,F01,regular\n",
        "bank_csv": "date,amount,sender,reference\n" +
            "2026-03-01,200.00,Parent One,Familie One\n",
        "expected_owed": [
            {"member_id": "M001", "amount": 15},
            {"member_id": "M002", "amount": 15},
            {"member_id": "M003", "amount": 15},
            {"member_id": "M004", "amount": 15},
        ],
    },
    {
        "name": "family_cap_not_reached",
        "members_csv": "member_id,name,birth_date,address,email,joined,family_id,status\n" +
            "M001,Parent,1980-01-01,123 Main St,one@example.ch,2010-01-01,F01,regular\n" +
            "M002,Child,2015-05-05,123 Main St,,2018-01-01,F01,regular\n",
        "bank_csv": "date,amount,sender,reference\n" +
            "2026-03-01,100.00,Parent,Familie One\n",
        "expected_owed": [
            {"member_id": "M001", "amount": 10},
            {"member_id": "M002", "amount": 10},
        ],
    },
    {
        "name": "late_joiner_half_fee",
        "members_csv": "member_id,name,birth_date,address,email,joined,family_id,status\n" +
            "M001,Adult Late,1985-01-01,123 Main St,adult@example.ch,2026-07-15,,regular\n" +
            "M002,Child Late,2015-01-01,456 Main St,,child@example.ch,2026-08-01,,regular\n" +
            "M003,Student Late,2005-01-01,789 Main St,student@example.ch,2026-09-01,,student\n" +
            "M004,Pensioner Late,1950-01-01,321 Main St,pensioner@example.ch,2026-07-01,,pensioner\n" +
            "M005,Adult Early,1985-06-01,654 Main St,early@example.ch,2020-01-01,,regular\n" +
            "M006,Child Early,2015-06-01,987 Main St,,childearly@example.ch,2020-01-01,,regular\n",
        "bank_csv": "date,amount,sender,reference\n" +
            "2026-03-01,120.00,Adult Early,Beitrag\n" +
            "2026-03-02,60.00,Child Early,Beitrag\n",
        "expected_owed": [
            {"member_id": "M001", "amount": 60},
            {"member_id": "M002", "amount": 30},
            {"member_id": "M003", "amount": 40},
            {"member_id": "M004", "amount": 40},
            {"member_id": "M005", "amount": 0},
            {"member_id": "M006", "amount": 0},
        ],
    },
    {
        "name": "split_payments",
        "members_csv": "member_id,name,birth_date,address,email,joined,family_id,status\n" +
            "M001,John Doe,1985-01-01,123 Main St,john@example.ch,2020-01-01,,regular\n" +
            "M002,Jane Smith,1990-02-02,456 Main St,jane@example.ch,2021-01-01,,student\n",
        "bank_csv": "date,amount,sender,reference\n" +
            "2026-02-01,60.00,John Doe,Beitrag Teil 1\n" +
            "2026-03-01,60.00,John Doe,Beitrag Teil 2\n" +
            "2026-04-01,30.00,Jane Smith,Beitrag Teil 1\n" +
            "2026-05-01,30.00,Jane Smith,Beitrag Teil 2\n",
        "expected_owed": [
            {"member_id": "M001", "amount": 0},
            {"member_id": "M002", "amount": 20},
        ],
    },
    {
        "name": "overpayment_no_refund",
        "members_csv": "member_id,name,birth_date,address,email,joined,family_id,status\n" +
            "M001,Overpayer,1985-01-01,123 Main St,over@example.ch,2020-01-01,,regular\n" +
            "M002,Child Payer,2015-01-01,456 Main St,,childover@example.ch,2020-01-01,,regular\n",
        "bank_csv": "date,amount,sender,reference\n" +
            "2026-01-15,200.00,Overpayer,Beitrag\n" +
            "2026-02-15,100.00,Child Payer,Beitrag\n",
        "expected_owed": [],
    },
    {
        "name": "unmatched_payments",
        "members_csv": "member_id,name,birth_date,address,email,joined,family_id,status\n" +
            "M001,Known Member,1985-01-01,123 Main St,known@example.ch,2020-01-01,,regular\n" +
            "M002,Another Member,1990-02-02,456 Main St,another@example.ch,2021-01-01,,regular\n",
        "bank_csv": "date,amount,sender,reference\n" +
            "2026-01-15,120.00,Known Member,Beitrag\n" +
            "2026-02-15,50.00,Unknown Person,Spende\n" +
            "2026-03-15,30.00,No Such Person,Beitrag\n",
        "expected_owed": [
            {"member_id": "M002", "amount": 120},
        ],
    },
    {
        "name": "misspelled_names_and_fuzzy_matching",
        "members_csv": "member_id,name,birth_date,address,email,joined,family_id,status\n" +
            "M001,Mueller Anna,1985-01-01,123 Main St,anna@example.ch,2020-01-01,,regular\n" +
            "M002,Hans Weber,1990-02-02,456 Main St,hans@example.ch,2021-01-01,,regular\n" +
            "M003,Frau Schmidt,1995-03-03,789 Main St,schmidt@example.ch,2022-01-01,,student\n" +
            "M004,Max Mustermann,2000-04-04,321 Main St,max@example.ch,2023-01-01,,regular\n",
        "bank_csv": "date,amount,sender,reference\n" +
            "2026-01-15,120.00,Anna Muller,Beitrag\n" +
            "2026-02-15,120.00,Weber Hans,Beitrag\n" +
            "2026-03-15,80.00,Schmidt Fr.,Beitrag\n" +
            "2026-04-15,60.00,Max M.,Beitrag\n",
        "expected_owed": [],
    },
    {
        "name": "member_id_takes_precedence",
        "members_csv": "member_id,name,birth_date,address,email,joined,family_id,status\n" +
            "M001,First Name,1985-01-01,123 Main St,first@example.ch,2020-01-01,,regular\n" +
            "M002,Second Name,1990-02-02,456 Main St,second@example.ch,2021-01-01,,regular\n" +
            "M003,Third Name,1995-03-03,789 Main St,third@example.ch,2022-01-01,,regular\n",
        "bank_csv": "date,amount,sender,reference\n" +
            "2026-01-15,120.00,First Name,M003 Beitrag\n" +
            "2026-02-15,60.00,Second Name,M001 Beitrag\n" +
            "2026-03-15,120.00,Third Name,Beitrag\n",
        "expected_owed": [
            {"member_id": "M003", "amount": 0},
        ],
    },
    {
        "name": "child_born_end_of_year",
        "members_csv": "member_id,name,birth_date,address,email,joined,family_id,status\n" +
            "M001,BornDec31,2008-12-31,123 Main St,,2020-01-01,,regular\n" +
            "M002,BornJan01,2008-01-01,456 Main St,,2020-01-01,,regular\n" +
            "M003,BornDec30,2008-12-30,789 Main St,,2020-01-01,,regular\n",
        "bank_csv": "date,amount,sender,reference\n" +
            "2026-01-15,120.00,BornJan01,Beitrag\n",
        "expected_owed": [
            {"member_id": "M001", "amount": 120},
            {"member_id": "M002", "amount": 0},
            {"member_id": "M003", "amount": 120},
        ],
    },
    {
        "name": "family_with_mixed_categories",
        "members_csv": "member_id,name,birth_date,address,email,joined,family_id,status\n" +
            "M001,Parent,1980-01-01,123 Main St,parent@example.ch,2010-01-01,F01,regular\n" +
            "M002,Student Child,2005-05-05,123 Main St,student@example.ch,2015-01-01,F01,student\n" +
            "M003,Young Child,2015-07-07,123 Main St,,2018-01-01,F01,regular\n",
        "bank_csv": "date,amount,sender,reference\n" +
            "2026-03-01,260.00,Parent,Familie One\n",
        "expected_owed": [
            {"member_id": "M001", "amount": 0},
            {"member_id": "M002", "amount": 0},
            {"member_id": "M003", "amount": 0},
        ],
    },
    {
        "name": "no_payments_at_all",
        "members_csv": "member_id,name,birth_date,address,email,joined,family_id,status\n" +
            "M001,Adult,1985-01-01,123 Main St,adult@example.ch,2020-01-01,,regular\n" +
            "M002,Child,2015-01-01,456 Main St,,2020-01-01,,regular\n" +
            "M003,Student,2005-01-01,789 Main St,student@example.ch,2021-01-01,,student\n" +
            "M004,Pensioner,1950-01-01,321 Main St,pensioner@example.ch,2022-01-01,,pensioner\n" +
            "M005,Honorary,1940-01-01,654 Main St,honorary@example.ch,2023-01-01,,honorary\n",
        "bank_csv": "date,amount,sender,reference\n",
        "expected_owed": [
            {"member_id": "M001", "amount": 120},
            {"member_id": "M002", "amount": 60},
            {"member_id": "M003", "amount": 80},
            {"member_id": "M004", "amount": 80},
            {"member_id": "M005", "amount": 0},
        ],
    },
]


def _run_scenario(scenario):
    """Run a single scenario and return the actual owed.csv content."""
    repo_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    with tempfile.TemporaryDirectory() as tmpdir:
        members_path = os.path.join(tmpdir, "members.csv")
        bank_path = os.path.join(tmpdir, "bank.csv")
        output_dir = os.path.join(tmpdir, "output")
        os.makedirs(output_dir)

        with open(members_path, "w", newline="") as f:
            f.write(scenario["members_csv"])
        with open(bank_path, "w", newline="") as f:
            f.write(scenario["bank_csv"])

        result = subprocess.run(
            ["bash", os.path.join(repo_root, "run.sh"), members_path, bank_path, output_dir],
            capture_output=True, text=True, timeout=30
        )
        assert result.returncode == 0, f"run.sh failed for {scenario['name']}: {result.stderr}"

        owed_path = os.path.join(output_dir, "owed.csv")
        assert os.path.exists(owed_path), f"owed.csv was not created for {scenario['name']}"

        with open(owed_path, "r", newline="") as f:
            reader = csv.DictReader(f)
            actual_owed = list(reader)

        return actual_owed


def _compare_owed(actual_owed, expected_owed, scenario_name):
    """Compare actual and expected owed lists."""
    actual_sorted = sorted(actual_owed, key=lambda x: x["member_id"])
    expected_sorted = sorted(expected_owed, key=lambda x: x["member_id"])

    if len(actual_sorted) != len(expected_sorted):
        return False, f"Expected {len(expected_sorted)} rows, got {len(actual_sorted)}"

    for actual, expected in zip(actual_sorted, expected_sorted):
        if actual["member_id"] != expected["member_id"]:
            return False, f"Member ID mismatch: {actual['member_id']} != {expected['member_id']}"
        try:
            actual_amount = round(float(actual["amount"]), 2)
        except (ValueError, KeyError):
            return False, f"Invalid amount for {expected['member_id']}: {actual.get('amount', 'N/A')}"
        if actual_amount != expected["amount"]:
            return False, f"Amount mismatch for {expected['member_id']}: {actual_amount} != {expected['amount']}"

    return True, ""


# Generate one test function per scenario
for scenario in SCENARIOS:
    scenario_name = scenario["name"]

    def make_test(sc):
        name = sc["name"]
        def test_func():
            actual_owed = _run_scenario(sc)
            ok, msg = _compare_owed(actual_owed, sc["expected_owed"], name)
            assert ok, f"Scenario '{name}' failed: {msg}"
        test_func.__name__ = f"test_{name}"
        return test_func

    test_func = make_test(scenario)
    globals()[f"test_{scenario_name}"] = test_func


if __name__ == "__main__":
    import sys
    test_funcs = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    passed = 0
    failed = 0
    for test_func in test_funcs:
        try:
            test_func()
            print(f"PASS: {test_func.__name__}")
            passed += 1
        except Exception as e:
            print(f"FAIL: {test_func.__name__}: {e}")
            failed += 1
    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
