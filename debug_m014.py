import csv
from collections import defaultdict
from datetime import datetime

def read_members(path):
    members = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            for k in row: row[k] = row[k].strip()
            members.append(row)
    return members

def read_bank(path):
    payments = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            for k in row: row[k] = row[k].strip()
            row['amount'] = float(row['amount'])
            payments.append(row)
    return payments

def calculate_fee(member, year=2026):
    status = member['status']
    if status == 'honorary':
        return 0
    joined_date = datetime.strptime(member['joined'], '%Y-%m-%d')
    late_joiner = (joined_date.year == year and joined_date.month > 6)
    birth_date = datetime.strptime(member['birth_date'], '%Y-%m-%d')
    age = year - birth_date.year
    if status == 'student':
        if age < 18:
            base_fee = 60
        else:
            base_fee = 80
    elif status == 'pensioner':
        base_fee = 80
    elif status == 'regular':
        if age < 18:
            base_fee = 60
        else:
            base_fee = 120
    else:
        base_fee = 120
    if late_joiner:
        base_fee = base_fee / 2
    return base_fee

members = read_members('examples/members.csv')
payments = read_bank('examples/bank.csv')

member_fees = {}
member_payments = defaultdict(float)
for m in members:
    member_fees[m['member_id']] = calculate_fee(m)

from main import match_payment
for p in payments:
    matched = match_payment(p, members)
    if matched:
        if len(matched) == 1:
            member_payments[matched[0]['member_id']] += p['amount']
            print(f"Payment {p['amount']:.2f} -> {matched[0]['member_id']} (total paid: {member_payments[matched[0]['member_id']]:.2f}, fee: {member_fees[matched[0]['member_id']]})")
        else:
            split = p['amount'] / len(matched)
            for m in matched:
                member_payments[m['member_id']] += split
                print(f"Payment {p['amount']:.2f} split to {m['member_id']} (share: {split:.2f}, total paid: {member_payments[m['member_id']]:.2f}, fee: {member_fees[m['member_id']]})")
    else:
        print(f"UNMATCHED: {p['amount']:.2f} from {p['sender']} - {p['reference']}")

print("\n--- M014 details ---")
print(f"Fee: {member_fees['M014']}, Paid: {member_payments['M014']}, Owes: {member_fees['M014'] - member_payments['M014']}")

print("\n--- All members ---")
for m in members:
    mid = m['member_id']
    fee = member_fees[mid]
    paid = member_payments[mid]
    owes = fee - paid
    if owes > 0.01:
        print(f"{mid}: fee={fee}, paid={paid}, owes={owes}")
    else:
        print(f"{mid}: fee={fee}, paid={paid}, owes=0")
