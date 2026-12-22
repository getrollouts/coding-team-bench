#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')
from club_fees import *

members = read_members('examples/members.csv')
payments = read_bank('examples/bank.csv')
members_by_id = {m['member_id']: m for m in members}

# Check all payments and their matches
for p in payments:
    matched = match_payment(p, members, members_by_id)
    print(f"Payment: {p['date']}, {p['amount']}, {p['sender']}, ref={p['reference']} -> matches: {matched}")

print("\n--- Checking specific payments ---")

# Payment for M012: "2026-03-01,120.00,Claudia Mueller,Mitgliederbeitrag"
p12 = [p for p in payments if p['sender'] == 'Claudia Mueller'][0]
print(f"\nM012 payment: {p12}")
print(f"  Reference: {p12['reference']}")
print(f"  Match by ID: {match_by_member_id(p12['reference'], members_by_id)}")
print(f"  Match by name: {match_by_sender_name(p12['sender'], members)}")

# Payment for M015: "2026-04-02,80.00,Hr. Weber,Beitrag Urs"
p15 = [p for p in payments if p['sender'] == 'Hr. Weber'][0]
print(f"\nM015 payment: {p15}")
print(f"  Reference: {p15['reference']}")
print(f"  Match by ID: {match_by_member_id(p15['reference'], members_by_id)}")
print(f"  Match by name: {match_by_sender_name(p15['sender'], members)}")

# Check M016 fee
m016 = [m for m in members if m['member_id'] == 'M016'][0]
print(f"\nM016 fee: {calculate_fee(m016)}")
print(f"  M016 status: {m016['status']}")
print(f"  M016 birth: {m016['birth_date']}")
print(f"  M016 age: {2026 - 2008} (year diff)")
