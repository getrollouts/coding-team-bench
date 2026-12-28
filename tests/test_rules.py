#!/usr/bin/env python3
"""Tests for all rules defined in CLIENT_SPEC.md."""
import unittest
import tempfile
import os
import json
import csv
import pandas as pd
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import main


def make_config(**overrides):
    config = {
        "year": 2026,
        "today": "2026-06-15",
        "fees": {"adult": 120, "youth": 60, "pensioner": 80, "student": 80, "honorary": 0},
        "family_cap": 100
    }
    config.update(overrides)
    return config


class TestConfig(unittest.TestCase):
    def test_config_parsing(self):
        """R-01: Config is parsed from config.json."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = make_config(today="2026-06-15")
            with open(os.path.join(tmpdir, "config.json"), "w") as f:
                json.dump(config, f)
            with open(os.path.join(tmpdir, "members.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["member_id","first_name","last_name","birth_date","joined","status"])
            main.run(tmpdir, os.path.join(tmpdir, "out"))
            self.assertTrue(os.path.exists(os.path.join(tmpdir, "out", "members_current.csv")))


class TestMemberOutput(unittest.TestCase):
    def test_basic_member(self):
        """R-03: A basic member appears in members_current with all fields."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = make_config()
            with open(os.path.join(tmpdir, "config.json"), "w") as f:
                json.dump(config, f)
            with open(os.path.join(tmpdir, "members.csv"), "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["member_id","first_name","last_name","birth_date","joined","status"])
                writer.writerow(["M001","John","Doe","1990-05-15","2020-01-01","regular"])
            main.run(tmpdir, os.path.join(tmpdir, "out"))
            members = pd.read_csv(os.path.join(tmpdir, "out", "members_current.csv"))
            self.assertEqual(len(members), 1)
            self.assertEqual(members.iloc[0]["member_id"], "M001")
            self.assertEqual(members.iloc[0]["first_name"], "John")

    def test_changes_within_today_are_applied(self):
        """R-04: Changes with date <= today are applied."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = make_config()
            with open(os.path.join(tmpdir, "config.json"), "w") as f:
                json.dump(config, f)
            with open(os.path.join(tmpdir, "members.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["member_id","first_name","last_name","birth_date","joined","status"])
                csv.writer(f).writerow(["M001","John","Doe","1990-05-15","2020-01-01","regular"])
            with open(os.path.join(tmpdir, "member_changes.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["change_id","date","member_id","field","new_value"])
                csv.writer(f).writerow(["C001","2026-06-15","M001","first_name","Jane"])
            main.run(tmpdir, os.path.join(tmpdir, "out"))
            members = pd.read_csv(os.path.join(tmpdir, "out", "members_current.csv"))
            self.assertEqual(members.iloc[0]["first_name"], "Jane")

    def test_unknown_member_rejected(self):
        """R-06: Changes for unknown members are rejected."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = make_config()
            with open(os.path.join(tmpdir, "config.json"), "w") as f:
                json.dump(config, f)
            with open(os.path.join(tmpdir, "members.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["member_id","first_name","last_name","birth_date","joined","status"])
                csv.writer(f).writerow(["M001","John","Doe","1990-05-15","2020-01-01","regular"])
            with open(os.path.join(tmpdir, "member_changes.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["change_id","date","member_id","field","new_value"])
                csv.writer(f).writerow(["C001","2026-06-15","M999","first_name","Jane"])
            main.run(tmpdir, os.path.join(tmpdir, "out"))
            rejected = pd.read_csv(os.path.join(tmpdir, "out", "rejected_changes.csv"))
            self.assertEqual(len(rejected), 1)
            self.assertEqual(rejected.iloc[0]["member_id"], "M999")


class TestFees(unittest.TestCase):
    def test_fee_half_annual(self):
        """R-12: Fee is computed for the half the member owes."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = make_config()
            with open(os.path.join(tmpdir, "config.json"), "w") as f:
                json.dump(config, f)
            with open(os.path.join(tmpdir, "members.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["member_id","first_name","last_name","birth_date","joined","status"])
                csv.writer(f).writerow(["M001","John","Doe","1990-05-15","2020-01-01","regular"])
            main.run(tmpdir, os.path.join(tmpdir, "out"))
            fees = pd.read_csv(os.path.join(tmpdir, "out", "fees.csv"))
            # Adult owes both H1 and H2, fee_h1 = 120/2 = 60, fee_h2 = 120/2 = 60
            self.assertAlmostEqual(float(fees.iloc[0]["fee_h1"]), 60.0)
            self.assertAlmostEqual(float(fees.iloc[0]["fee_h2"]), 60.0)

    def test_age_based_pensioner(self):
        """R-19: Age >= 65 gives pensioner fee class."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = make_config()
            with open(os.path.join(tmpdir, "config.json"), "w") as f:
                json.dump(config, f)
            with open(os.path.join(tmpdir, "members.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["member_id","first_name","last_name","birth_date","joined","status"])
                csv.writer(f).writerow(["M001","John","Doe","1960-01-01","2020-01-01","pensioner"])
            main.run(tmpdir, os.path.join(tmpdir, "out"))
            members = pd.read_csv(os.path.join(tmpdir, "out", "members_current.csv"))
            self.assertEqual(members.iloc[0]["status"], "pensioner")
            fees = pd.read_csv(os.path.join(tmpdir, "out", "fees.csv"))
            # Pensioner fee_h1 = 80/2 = 40
            self.assertAlmostEqual(float(fees.iloc[0]["fee_h1"]), 40.0)

    def test_youth_under_18(self):
        """R-18: Age < 18 gives youth fee class."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = make_config()
            with open(os.path.join(tmpdir, "config.json"), "w") as f:
                json.dump(config, f)
            with open(os.path.join(tmpdir, "members.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["member_id","first_name","last_name","birth_date","joined","status"])
                csv.writer(f).writerow(["M001","John","Doe","2010-01-01","2020-01-01","regular"])
            main.run(tmpdir, os.path.join(tmpdir, "out"))
            fees = pd.read_csv(os.path.join(tmpdir, "out", "fees.csv"))
            # Youth fee_h1 = 60/2 = 30
            self.assertAlmostEqual(float(fees.iloc[0]["fee_h1"]), 30.0)

    def test_honorary(self):
        """R-21: Honorary members pay 0."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = make_config()
            with open(os.path.join(tmpdir, "config.json"), "w") as f:
                json.dump(config, f)
            with open(os.path.join(tmpdir, "members.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["member_id","first_name","last_name","birth_date","joined","status"])
                csv.writer(f).writerow(["M001","John","Doe","1990-01-01","2020-01-01","honorary"])
            main.run(tmpdir, os.path.join(tmpdir, "out"))
            members = pd.read_csv(os.path.join(tmpdir, "out", "members_current.csv"))
            self.assertEqual(members.iloc[0]["status"], "honorary")
            fees = pd.read_csv(os.path.join(tmpdir, "out", "fees.csv"))
            self.assertAlmostEqual(float(fees.iloc[0]["fee_h1"]), 0.0)

    def test_student_status(self):
        """R-20: Status student gives fee class student."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = make_config()
            with open(os.path.join(tmpdir, "config.json"), "w") as f:
                json.dump(config, f)
            with open(os.path.join(tmpdir, "members.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["member_id","first_name","last_name","birth_date","joined","status"])
                csv.writer(f).writerow(["M001","John","Doe","1990-01-01","2020-01-01","student"])
            main.run(tmpdir, os.path.join(tmpdir, "out"))
            members = pd.read_csv(os.path.join(tmpdir, "out", "members_current.csv"))
            self.assertEqual(members.iloc[0]["status"], "student")
            fees = pd.read_csv(os.path.join(tmpdir, "out", "fees.csv"))
            # Student fee_h1 = 80/2 = 40
            self.assertAlmostEqual(float(fees.iloc[0]["fee_h1"]), 40.0)

    def test_pensioner_status(self):
        """R-20: Status pensioner gives fee class pensioner."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = make_config()
            with open(os.path.join(tmpdir, "config.json"), "w") as f:
                json.dump(config, f)
            with open(os.path.join(tmpdir, "members.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["member_id","first_name","last_name","birth_date","joined","status"])
                csv.writer(f).writerow(["M001","John","Doe","1958-01-01","2020-01-01","pensioner"])
            main.run(tmpdir, os.path.join(tmpdir, "out"))
            members = pd.read_csv(os.path.join(tmpdir, "out", "members_current.csv"))
            self.assertEqual(members.iloc[0]["status"], "pensioner")
            fees = pd.read_csv(os.path.join(tmpdir, "out", "fees.csv"))
            # Pensioner fee_h1 = 80/2 = 40
            self.assertAlmostEqual(float(fees.iloc[0]["fee_h1"]), 40.0)

    def test_status_change_affects_fee_class(self):
        """R-20: A status change affects the fee class on the day it takes effect."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = make_config()
            with open(os.path.join(tmpdir, "config.json"), "w") as f:
                json.dump(config, f)
            with open(os.path.join(tmpdir, "members.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["member_id","first_name","last_name","birth_date","joined","status"])
                csv.writer(f).writerow(["M001","John","Doe","1990-01-01","2020-01-01","regular"])
            with open(os.path.join(tmpdir, "member_changes.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["change_id","date","member_id","field","new_value"])
                csv.writer(f).writerow(["C001","2026-07-01","M001","status","student"])
            main.run(tmpdir, os.path.join(tmpdir, "out"))
            fees = pd.read_csv(os.path.join(tmpdir, "out", "fees.csv"))
            # H2 starts 2026-07-01, so H2 should be student class, fee_h2 = 80/2 = 40
            self.assertAlmostEqual(float(fees.iloc[0]["fee_h2"]), 40.0)

    def test_discount_applied(self):
        """R-22: Discounts from discounts.csv are applied."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = make_config()
            with open(os.path.join(tmpdir, "config.json"), "w") as f:
                json.dump(config, f)
            with open(os.path.join(tmpdir, "members.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["member_id","first_name","last_name","birth_date","joined","status"])
                csv.writer(f).writerow(["M001","John","Doe","1990-01-01","2020-01-01","regular"])
            with open(os.path.join(tmpdir, "discounts.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["member_id","year","percent"])
                csv.writer(f).writerow(["M001","2026","10"])
            main.run(tmpdir, os.path.join(tmpdir, "out"))
            fees = pd.read_csv(os.path.join(tmpdir, "out", "fees.csv"))
            # Adult fee = 120, discount 10% = 12, fee = 120 - 12 = 108
            self.assertAlmostEqual(float(fees.iloc[0]["fee"]), 108.0)

    def test_all_output_files_created(self):
        """All required output files are created."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = make_config()
            with open(os.path.join(tmpdir, "config.json"), "w") as f:
                json.dump(config, f)
            with open(os.path.join(tmpdir, "members.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["member_id","first_name","last_name","birth_date","joined","status"])
                csv.writer(f).writerow(["M001","John","Doe","1990-01-01","2020-01-01","regular"])
            main.run(tmpdir, os.path.join(tmpdir, "out"))
            expected_files = ["members_current.csv", "fees.csv", "duplicates.csv",
                            "rejected_changes.csv", "audit.csv"]
            for fname in expected_files:
                self.assertTrue(os.path.exists(os.path.join(tmpdir, "out", fname)), f"Missing {fname}")

    def test_amount_format(self):
        """Amounts are formatted with exactly 2 decimal places."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = make_config()
            with open(os.path.join(tmpdir, "config.json"), "w") as f:
                json.dump(config, f)
            with open(os.path.join(tmpdir, "members.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["member_id","first_name","last_name","birth_date","joined","status"])
                csv.writer(f).writerow(["M001","John","Doe","1990-01-01","2020-01-01","regular"])
            main.run(tmpdir, os.path.join(tmpdir, "out"))
            with open(os.path.join(tmpdir, "out", "fees.csv")) as f:
                content = f.read()
            self.assertIn("120.00", content)

    def test_iban_stored(self):
        """R-08: IBAN is stored in members_current."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = make_config()
            with open(os.path.join(tmpdir, "config.json"), "w") as f:
                json.dump(config, f)
            with open(os.path.join(tmpdir, "members.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["member_id","first_name","last_name","birth_date","joined","status","iban"])
                csv.writer(f).writerow(["M001","John","Doe","1990-01-01","2020-01-01","regular","CH9300762011623852930"])
            with open(os.path.join(tmpdir, "member_changes.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["change_id","date","member_id","field","new_value"])
            main.run(tmpdir, os.path.join(tmpdir, "out"))
            members = pd.read_csv(os.path.join(tmpdir, "out", "members_current.csv"))
            self.assertIn("iban", members.columns)
            self.assertEqual(members.iloc[0]["iban"], "CH9300762011623852930")


class TestDuplicates(unittest.TestCase):
    def test_duplicate_by_email(self):
        """R-09: Members with the same email (case-insensitive) are duplicates."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = make_config()
            with open(os.path.join(tmpdir, "config.json"), "w") as f:
                json.dump(config, f)
            with open(os.path.join(tmpdir, "members.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["member_id","first_name","last_name","birth_date","joined","status","email"])
                csv.writer(f).writerow(["M001","John","Doe","1990-01-01","2020-01-01","regular","test@example.com"])
                csv.writer(f).writerow(["M002","Jane","Doe","1990-01-01","2020-01-01","regular","other@example.com"])
            with open(os.path.join(tmpdir, "member_changes.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["change_id","date","member_id","field","new_value"])
                csv.writer(f).writerow(["C001","2026-06-01","M002","email","TEST@EXAMPLE.COM"])
            main.run(tmpdir, os.path.join(tmpdir, "out"))
            dups = pd.read_csv(os.path.join(tmpdir, "out", "duplicates.csv"))
            self.assertEqual(len(dups), 1)
            self.assertIn(dups.iloc[0]["reason"], ["email"])


class TestAudit(unittest.TestCase):
    def test_audit_records_change(self):
        """R-07: Audit.csv records all changes."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = make_config()
            with open(os.path.join(tmpdir, "config.json"), "w") as f:
                json.dump(config, f)
            with open(os.path.join(tmpdir, "members.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["member_id","first_name","last_name","birth_date","joined","status"])
                csv.writer(f).writerow(["M001","John","Doe","1990-01-01","2020-01-01","regular"])
            with open(os.path.join(tmpdir, "member_changes.csv"), "w", newline="") as f:
                csv.writer(f).writerow(["change_id","date","member_id","field","new_value"])
                csv.writer(f).writerow(["C001","2026-06-15","M001","first_name","Jane"])
            main.run(tmpdir, os.path.join(tmpdir, "out"))
            audit = pd.read_csv(os.path.join(tmpdir, "out", "audit.csv"))
            self.assertEqual(len(audit), 1)
            self.assertEqual(audit.iloc[0]["field"], "first_name")


if __name__ == "__main__":
    unittest.main()
