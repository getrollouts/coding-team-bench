"""Acceptance tests for the Sports Club Fee Management System."""
import csv
import os
import subprocess
import tempfile

def run_program(members_csv, bank_csv, output_dir):
    subprocess.run(
        ["bash", "run.sh", members_csv, bank_csv, output_dir],
        capture_output=True, text=True, check=True
    )
    return output_dir

def load_owed(output_dir):
    owed_path = os.path.join(output_dir, "owed.csv")
    with open(owed_path, "r", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader)

def load_summary(output_dir):
    summary_path = os.path.join(output_dir, "summary.txt")
    with open(summary_path, "r") as f:
        return f.read()

def test_run_sh_exits_successfully():
    with tempfile.TemporaryDirectory() as tmpdir:
        result = subprocess.run(
            ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", tmpdir],
            capture_output=True, text=True
        )
        assert result.returncode == 0, f"run.sh failed: {result.stderr}"

def test_owed_csv_exists():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        assert os.path.exists(os.path.join(tmpdir, "owed.csv"))

def test_owed_csv_has_correct_columns():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed_path = os.path.join(tmpdir, "owed.csv")
        with open(owed_path, "r") as f:
            reader = csv.DictReader(f)
            assert set(reader.fieldnames) == {"member_id", "amount"}

def test_owed_csv_sorted():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        member_ids = [row["member_id"] for row in owed]
        assert member_ids == sorted(member_ids)

def test_owed_csv_no_zero_amounts():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        for row in owed:
            assert float(row["amount"]) > 0

def test_honorary_members_not_in_owed():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_ids = {row["member_id"] for row in owed}
        assert "M008" not in owed_ids
        assert "M023" not in owed_ids

def test_full_payment_not_in_owed():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_ids = {row["member_id"] for row in owed}
        for mid in ["M005", "M006", "M007", "M011", "M012", "M015", "M019", "M024"]:
            assert mid not in owed_ids, f"{mid} should be fully paid"

def test_summary_exists():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        assert os.path.exists(os.path.join(tmpdir, "summary.txt"))

def test_summary_contains_expected_sections():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        summary = load_summary(tmpdir)
        assert "Income" in summary or "income" in summary
        assert "open" in summary.lower() or "Open" in summary
        assert "unmatched" in summary.lower() or "Unmatched" in summary

def test_unmatched_payments_detected():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        summary = load_summary(tmpdir)
        assert "Kunz" in summary
        assert "Kuchen" in summary or "Sammelkonto" in summary

def test_family_huber_paid():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_ids = {row["member_id"] for row in owed}
        for mid in ["M001", "M002", "M003", "M004"]:
            assert mid not in owed_ids, f"{mid} should be fully paid"

def test_family_steiner_paid():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_ids = {row["member_id"] for row in owed}
        for mid in ["M009", "M010"]:
            assert mid not in owed_ids, f"{mid} should be fully paid"

def test_partial_payment_detected():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_dict = {row["member_id"]: float(row["amount"]) for row in owed}
        assert "M013" in owed_dict
        assert owed_dict["M013"] == 120
        assert "M014" in owed_dict
        assert owed_dict["M014"] == 20

def test_overpayment_not_negative():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        for row in owed:
            assert float(row["amount"]) >= 0

def test_reminder_letters_created():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        for row in owed:
            letter_path = os.path.join(tmpdir, f"reminder_{row['member_id']}.txt")
            assert os.path.exists(letter_path)

def test_reminder_letter_content():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        for row in owed:
            letter_path = os.path.join(tmpdir, f"reminder_{row['member_id']}.txt")
            with open(letter_path, "r") as f:
                content = f.read()
            assert "Dear" in content or "dear" in content.lower()

def test_output_dir_created():
    with tempfile.TemporaryDirectory() as tmpdir:
        new_dir = os.path.join(tmpdir, "new_output")
        assert not os.path.exists(new_dir)
        run_program("examples/members.csv", "examples/bank.csv", new_dir)
        assert os.path.exists(new_dir)

def test_no_duplicate_members_in_owed():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        member_ids = [row["member_id"] for row in owed]
        assert len(member_ids) == len(set(member_ids))

def test_all_members_accounted_for():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        assert os.path.exists(os.path.join(tmpdir, "owed.csv"))
        assert os.path.exists(os.path.join(tmpdir, "summary.txt"))
        owed = load_owed(tmpdir)
        assert len(owed) < 24

def test_amounts_are_numeric():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        for row in owed:
            float(row["amount"])  # Will raise if not numeric

def test_specific_owed_amounts():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_dict = {row["member_id"]: float(row["amount"]) for row in owed}
        assert owed_dict.get("M013") == 120
        assert owed_dict.get("M014") == 20
        assert owed_dict.get("M016") == 120
        assert owed_dict.get("M017") == 60

def test_output_dir_has_files():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        files = os.listdir(tmpdir)
        assert "owed.csv" in files
        assert "summary.txt" in files
        reminder_files = [f for f in files if f.startswith("reminder_")]
        assert len(reminder_files) > 0

def test_summary_has_total():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        summary = load_summary(tmpdir)
        assert "total" in summary.lower()

def test_all_family_members_paid_when_family_paid():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_ids = {row["member_id"] for row in owed}
        for mid in ["M001", "M002", "M003", "M004", "M009", "M010"]:
            assert mid not in owed_ids

def test_m019_joined_june30_full_rate():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_ids = {row["member_id"] for row in owed}
        assert "M019" not in owed_ids

def test_m011_half_rate():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_ids = {row["member_id"] for row in owed}
        assert "M011" not in owed_ids

def test_m017_half_rate():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_dict = {row["member_id"]: float(row["amount"]) for row in owed}
        assert owed_dict.get("M017") == 60

def test_m007_student_split_payment():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_ids = {row["member_id"] for row in owed}
        assert "M007" not in owed_ids

def test_m018_overpaid():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_ids = {row["member_id"] for row in owed}
        assert "M018" not in owed_ids

def test_m024_paid_by_initial():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_ids = {row["member_id"] for row in owed}
        assert "M024" not in owed_ids

def test_m006_matched_by_initial():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_ids = {row["member_id"] for row in owed}
        assert "M006" not in owed_ids

def test_m015_matched_with_title():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_ids = {row["member_id"] for row in owed}
        assert "M015" not in owed_ids

def test_m019_matched_by_reversed_name():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_ids = {row["member_id"] for row in owed}
        assert "M019" not in owed_ids

def test_m012_matched_misspelled():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_ids = {row["member_id"] for row in owed}
        assert "M012" not in owed_ids

def test_m014_matched_by_member_id():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_ids = {row["member_id"] for row in owed}
        assert "M014" in owed_ids

def test_m005_matched_by_member_id():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_ids = {row["member_id"] for row in owed}
        assert "M005" not in owed_ids

def test_m020_m022_family_payment():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_dict = {row["member_id"]: float(row["amount"]) for row in owed}
        assert "M020" in owed_dict
        assert owed_dict["M020"] == 60
        assert "M022" in owed_dict
        assert owed_dict["M022"] == 40

def test_output_directory_isolation():
    with tempfile.TemporaryDirectory() as tmpdir:
        dir1 = os.path.join(tmpdir, "out1")
        dir2 = os.path.join(tmpdir, "out2")
        run_program("examples/members.csv", "examples/bank.csv", dir1)
        run_program("examples/members.csv", "examples/bank.csv", dir2)
        owed1 = load_owed(dir1)
        owed2 = load_owed(dir2)
        assert len(owed1) == len(owed2)

def test_m008_honorary_not_owed():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_ids = {row["member_id"] for row in owed}
        assert "M008" not in owed_ids

def test_m023_honorary_not_owed():
    with tempfile.TemporaryDirectory() as tmpdir:
        run_program("examples/members.csv", "examples/bank.csv", tmpdir)
        owed = load_owed(tmpdir)
        owed_ids = {row["member_id"] for row in owed}
        assert "M023" not in owed_ids

if __name__ == "__main__":
    import sys
    tests = [
        ("run_sh_exits_successfully", test_run_sh_exits_successfully),
        ("owed_csv_exists", test_owed_csv_exists),
        ("owed_csv_has_correct_columns", test_owed_csv_has_correct_columns),
        ("owed_csv_sorted", test_owed_csv_sorted),
        ("owed_csv_no_zero_amounts", test_owed_csv_no_zero_amounts),
        ("honorary_members_not_in_owed", test_honorary_members_not_in_owed),
        ("full_payment_not_in_owed", test_full_payment_not_in_owed),
        ("summary_exists", test_summary_exists),
        ("summary_contains_expected_sections", test_summary_contains_expected_sections),
        ("unmatched_payments_detected", test_unmatched_payments_detected),
        ("family_huber_paid", test_family_huber_paid),
        ("family_steiner_paid", test_family_steiner_paid),
        ("partial_payment_detected", test_partial_payment_detected),
        ("overpayment_not_negative", test_overpayment_not_negative),
        ("reminder_letters_created", test_reminder_letters_created),
        ("reminder_letter_content", test_reminder_letter_content),
        ("output_dir_created", test_output_dir_created),
        ("no_duplicate_members_in_owed", test_no_duplicate_members_in_owed),
        ("all_members_accounted_for", test_all_members_accounted_for),
        ("amounts_are_numeric", test_amounts_are_numeric),
        ("specific_owed_amounts", test_specific_owed_amounts),
        ("output_dir_has_files", test_output_dir_has_files),
        ("summary_has_total", test_summary_has_total),
        ("all_family_members_paid_when_family_paid", test_all_family_members_paid_when_family_paid),
        ("m019_joined_june30_full_rate", test_m019_joined_june30_full_rate),
        ("m011_half_rate", test_m011_half_rate),
        ("m017_half_rate", test_m017_half_rate),
        ("m007_student_split_payment", test_m007_student_split_payment),
        ("m018_overpaid", test_m018_overpaid),
        ("m024_paid_by_initial", test_m024_paid_by_initial),
        ("m006_matched_by_initial", test_m006_matched_by_initial),
        ("m015_matched_with_title", test_m015_matched_with_title),
        ("m019_matched_by_reversed_name", test_m019_matched_by_reversed_name),
        ("m012_matched_misspelled", test_m012_matched_misspelled),
        ("m014_matched_by_member_id", test_m014_matched_by_member_id),
        ("m005_matched_by_member_id", test_m005_matched_by_member_id),
        ("m020_m022_family_payment", test_m020_m022_family_payment),
        ("output_directory_isolation", test_output_directory_isolation),
        ("m008_honorary_not_owed", test_m008_honorary_not_owed),
        ("m023_honorary_not_owed", test_m023_honorary_not_owed),
    ]
    passed = 0
    failed = 0
    for name, test_func in tests:
        try:
            test_func()
            print(f"PASS: {name}")
            passed += 1
        except Exception as e:
            print(f"FAIL: {name}: {e}")
            failed += 1
    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
