import csv
import os
import tempfile
import shutil

# Test cases
test_cases = [
    {
        "name": "Basic fee calculation",
        "members": [
            ["member_id","name","birth_date","address","email","joined","family_id","status"],
            ["M001","John Doe","1990-01-01","123 Main St","john@example.com","2020-01-01","","regular"],
            ["M002","Jane Smith","2010-06-15","456 Oak St","jane@example.com","2020-01-01","","regular"],
            ["M003","Bob Jones","1985-05-05","789 Pine St","bob@example.com","2020-01-01","","student"],
            ["M004","Alice Brown","1950-03-03","321 Elm St","alice@example.com","2020-01-01","","pensioner"],
            ["M005","Charlie White","1970-07-07","654 Maple St","charlie@example.com","2020-01-01","","honorary"],
        ],
        "payments": [
            ["date","amount","sender","reference"],
            ["2026-01-15","120","John Doe","Beitrag 2026"],
            ["2026-01-15","60","Jane Smith","Beitrag 2026"],
            ["2026-01-15","80","Bob Jones","Beitrag 2026"],
            ["2026-01-15","80","Alice Brown","Beitrag 2026"],
        ],
        "expected_outstanding": {
            "M001": 0,
            "M002": 0,
            "M003": 0,
            "M004": 0,
            "M005": 0,
        }
    },
    {
        "name": "Family cap",
        "members": [
            ["member_id","name","birth_date","address","email","joined","family_id","status"],
            ["M001","Parent One","1980-01-01","123 Main St","","2020-01-01","F01","regular"],
            ["M002","Parent Two","1982-01-01","123 Main St","","2020-01-01","F01","regular"],
            ["M003","Child One","2010-01-01","123 Main St","","2020-01-01","F01","regular"],
        ],
        "payments": [
            ["date","amount","sender","reference"],
            ["2026-01-15","260","Parent One","Familie One"],
        ],
        "expected_outstanding": {
            "M001": 0,
            "M002": 0,
            "M003": 0,
        }
    },
    {
        "name": "Half fee for late joiners",
        "members": [
            ["member_id","name","birth_date","address","email","joined","family_id","status"],
            ["M001","Late Joiner","1990-01-01","123 Main St","","2026-07-15","","regular"],
            ["M002","Early Joiner","1990-01-01","123 Main St","","2026-06-30","","regular"],
        ],
        "payments": [],
        "expected_outstanding": {
            "M001": 60,  # half of 120
            "M002": 120,  # full fee
        }
    },
    {
        "name": "Member ID in reference",
        "members": [
            ["member_id","name","birth_date","address","email","joined","family_id","status"],
            ["M001","John Doe","1990-01-01","123 Main St","john@example.com","2020-01-01","","regular"],
        ],
        "payments": [
            ["date","amount","sender","reference"],
            ["2026-01-15","120","Someone Else","Beitrag M001"],
        ],
        "expected_outstanding": {
            "M001": 0,
        }
    },
]

# Import the module
import sys
sys.path.insert(0, '.')
from club_fees import load_members, load_bank, calculate_fee, assign_payments, calculate_outstanding, get_age_at_year

print("Running tests...")
all_passed = True

for tc in test_cases:
    print(f"\nTest: {tc['name']}")
    
    # Create temp files
    tmpdir = tempfile.mkdtemp()
    members_file = os.path.join(tmpdir, 'members.csv')
    bank_file = os.path.join(tmpdir, 'bank.csv')
    
    with open(members_file, 'w', newline='') as f:
        writer = csv.writer(f)
        for row in tc['members']:
            writer.writerow(row)
    
    with open(bank_file, 'w', newline='') as f:
        writer = csv.writer(f)
        for row in tc['payments']:
            writer.writerow(row)
    
    members = load_members(members_file)
    payments = load_bank(bank_file)
    
    member_payments, family_payments, unmatched = assign_payments(members, payments)
    outstanding = calculate_outstanding(members, member_payments, family_payments)
    
    passed = True
    for mid, expected in tc['expected_outstanding'].items():
        actual = outstanding.get(mid, 0)
        if abs(actual - expected) > 0.01:
            print(f"  FAIL: {mid} expected {expected}, got {actual}")
            passed = False
            all_passed = False
    
    if passed:
        print(f"  PASS")
    
    shutil.rmtree(tmpdir)

if all_passed:
    print("\nAll tests passed!")
else:
    print("\nSome tests failed!")
