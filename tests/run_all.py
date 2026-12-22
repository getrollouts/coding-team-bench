import subprocess
import json
import csv
import os
import tempfile
import shutil

def run_scenario(scenario):
    name = scenario['name']
    members_csv = scenario['members_csv']
    bank_csv = scenario['bank_csv']
    expected_owed = scenario['expected_owed']
    tmpdir = tempfile.mkdtemp()
    members_file = os.path.join(tmpdir, 'members.csv')
    bank_file = os.path.join(tmpdir, 'bank.csv')
    output_dir = os.path.join(tmpdir, 'output')
    try:
        with open(members_file, 'w') as f:
            f.write(members_csv)
        with open(bank_file, 'w') as f:
            f.write(bank_csv)
        result = subprocess.run(
            ['bash', 'run.sh', members_file, bank_file, output_dir],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode != 0:
            return 'FAIL: run.sh exited with code ' + str(result.returncode) + ': ' + result.stderr[:200]
        owed_file = os.path.join(output_dir, 'owed.csv')
        if not os.path.exists(owed_file):
            return 'FAIL: owed.csv not created'
        with open(owed_file, 'r') as f:
            reader = csv.DictReader(f)
            actual_owed = []
            for row in reader:
                actual_owed.append({
                    'member_id': row['member_id'],
                    'amount': float(row['amount'])
                })
        if len(actual_owed) != len(expected_owed):
            return 'FAIL: expected ' + str(len(expected_owed)) + ' rows, got ' + str(len(actual_owed))
        for i in range(len(actual_owed)):
            actual = actual_owed[i]
            expected = expected_owed[i]
            if actual['member_id'] != expected['member_id']:
                return 'FAIL: row ' + str(i) + ': member_id mismatch: ' + actual['member_id'] + ' vs ' + expected['member_id']
            if abs(actual['amount'] - expected['amount']) > 0.01:
                return 'FAIL: row ' + str(i) + ': amount mismatch: ' + str(actual['amount']) + ' vs ' + str(expected['amount'])
        return 'PASS'
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def run_unit_tests():
    import sys
    sys.path.insert(0, '.')
    from club_fees import (
        is_child, is_late_joiner, calculate_individual_fee,
        normalize_name_v2, extract_member_id_from_reference
    )
    from datetime import datetime
    tests_passed = 0
    tests_failed = 0
    results = []
    member_child = {'birth_date': datetime(2015, 6, 15), 'joined': datetime(2020, 1, 1)}
    member_adult = {'birth_date': datetime(1980, 1, 1), 'joined': datetime(2020, 1, 1)}
    member_bday_jan2 = {'birth_date': datetime(2008, 1, 2), 'joined': datetime(2020, 1, 1)}
    if is_child(member_child, 2026):
        tests_passed += 1
    else:
        tests_failed += 1
        results.append('FAIL: is_child(2015-06-15, 2026) should be True')
    if not is_child(member_adult, 2026):
        tests_passed += 1
    else:
        tests_failed += 1
        results.append('FAIL: is_child(1980-01-01, 2026) should be False')
    if is_child(member_bday_jan2, 2026):
        tests_passed += 1
    else:
        tests_failed += 1
        results.append('FAIL: is_child(2008-01-02, 2026) should be True')
    member_early = {'joined': datetime(2026, 6, 30)}
    member_late = {'joined': datetime(2026, 7, 1)}
    member_other_year = {'joined': datetime(2025, 7, 1)}
    if not is_late_joiner(member_early, 2026):
        tests_passed += 1
    else:
        tests_failed += 1
        results.append('FAIL: is_late_joiner(2026-06-30, 2026) should be False')
    if is_late_joiner(member_late, 2026):
        tests_passed += 1
    else:
        tests_failed += 1
        results.append('FAIL: is_late_joiner(2026-07-01, 2026) should be True')
    if not is_late_joiner(member_other_year, 2026):
        tests_passed += 1
    else:
        tests_failed += 1
        results.append('FAIL: is_late_joiner(2025-07-01, 2026) should be False')
    member_regular_adult = {'status': 'regular', 'birth_date': datetime(1980, 1, 1), 'joined': datetime(2020, 1, 1)}
    member_regular_child = {'status': 'regular', 'birth_date': datetime(2015, 6, 15), 'joined': datetime(2020, 1, 1)}
    member_student = {'status': 'student', 'birth_date': datetime(2000, 1, 1), 'joined': datetime(2020, 1, 1)}
    member_pensioner = {'status': 'pensioner', 'birth_date': datetime(1950, 1, 1), 'joined': datetime(2020, 1, 1)}
    member_honorary = {'status': 'honorary', 'birth_date': datetime(1940, 1, 1), 'joined': datetime(2020, 1, 1)}
    member_late_fee = {'status': 'regular', 'birth_date': datetime(1980, 1, 1), 'joined': datetime(2026, 7, 1)}
    if calculate_individual_fee(member_regular_adult, 2026) == 120.0:
        tests_passed += 1
    else:
        tests_failed += 1
        results.append('FAIL: regular adult fee should be 120')
    if calculate_individual_fee(member_regular_child, 2026) == 60.0:
        tests_passed += 1
    else:
        tests_failed += 1
        results.append('FAIL: regular child fee should be 60')
    if calculate_individual_fee(member_student, 2026) == 80.0:
        tests_passed += 1
    else:
        tests_failed += 1
        results.append('FAIL: student fee should be 80')
    if calculate_individual_fee(member_pensioner, 2026) == 80.0:
        tests_passed += 1
    else:
        tests_failed += 1
        results.append('FAIL: pensioner fee should be 80')
    if calculate_individual_fee(member_honorary, 2026) == 0.0:
        tests_passed += 1
    else:
        tests_failed += 1
        results.append('FAIL: honorary fee should be 0')
    if calculate_individual_fee(member_late_fee, 2026) == 60.0:
        tests_passed += 1
    else:
        tests_failed += 1
        results.append('FAIL: late joiner fee should be 60')
    if normalize_name_v2('Hr. Weber') == 'weber':
        tests_passed += 1
    else:
        tests_failed += 1
        results.append('FAIL: normalize_name_v2(Hr. Weber) should be weber')
    if normalize_name_v2('S. Meier') == 'meier':
        tests_passed += 1
    else:
        tests_failed += 1
        results.append('FAIL: normalize_name_v2(S. Meier) should be meier')
    if extract_member_id_from_reference('Beitrag 2026 M005') == 'M005':
        tests_passed += 1
    else:
        tests_failed += 1
        results.append('FAIL: extract_member_id_from_reference should find M005')
    if extract_member_id_from_reference('No member here') is None:
        tests_passed += 1
    else:
        tests_failed += 1
        results.append('FAIL: extract_member_id_from_reference should return None')
    return tests_passed, tests_failed, results


def main():
    with open('scenarios.json', 'r') as f:
        scenarios = json.load(f)
    all_results = []
    total_pass = 0
    total_fail = 0
    unit_pass, unit_fail, unit_results = run_unit_tests()
    total_pass += unit_pass
    total_fail += unit_fail
    for r in unit_results:
        all_results.append(r)
    all_results.append('PASS: unit tests (' + str(unit_pass) + '/' + str(unit_pass + unit_fail) + ')')
    for scenario in scenarios:
        result = run_scenario(scenario)
        if result.startswith('PASS'):
            total_pass += 1
        else:
            total_fail += 1
        all_results.append(result + ': ' + scenario['name'])
    for r in all_results:
        print(r)
    print('RESULT passed=' + str(total_pass) + ' failed=' + str(total_fail))
    if total_fail > 0:
        exit(1)


if __name__ == '__main__':
    main()
