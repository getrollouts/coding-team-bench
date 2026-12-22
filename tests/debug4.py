#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')
from club_fees import *

members = read_members('examples/members.csv')
payments = read_bank('examples/bank.csv')
members_by_id = {m['member_id']: m for m in members}

# Check all payments and their matches
print("=== Payment matching ===")
for p in payments:
    matched = match_payment(p, members, members_by_id)
    print(f"Payment: {p['date']}, {p['amount']}, {p['sender']}, ref={p['reference']} -> matches: {matched}")

print("\n=== Specific tests ===")
# Claudia Mueller should only match Claudia Müller (M012), not Stefan Müller (M013)
print(f"Claudia Mueller matches: {match_by_sender_name('Claudia Mueller', members)}")
# Hr. Weber should only match Urs Weber (M015), not Mia Weber (M016)
print(f"Hr. Weber matches: {match_by_sender_name('Hr. Weber', members)}")
# Zimmermann (1 part) should match no one now
print(f"Zimmermann matches: {match_by_sender_name('Zimmermann', members)}")
# Sabine Zimmermann should only match Sabine Zimmermann (M021)
print(f"Sabine Zimmermann matches: {match_by_sender_name('Sabine Zimmermann', members)}")
# P. Steiner should match Patrick Steiner (M010) but not Laura Steiner (M009)
print(f"P. Steiner matches: {match_by_sender_name('P. Steiner', members)}")
