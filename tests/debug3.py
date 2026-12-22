#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')
from club_fees import *

# Let's trace the matching
print("=== Claudia Mueller vs Claudia Müller ===")
print(f"  sender_parts: {split_name_for_match('Claudia Mueller')}")
print(f"  member_parts (Claudia Müller): {split_name_for_match('Claudia Müller')}")
print(f"  member_parts (Stefan Müller): {split_name_for_match('Stefan Müller')}")

print("\n=== Hr. Weber vs Urs Weber ===")
print(f"  sender_parts: {split_name_for_match('Hr. Weber')}")
print(f"  member_parts (Urs Weber): {split_name_for_match('Urs Weber')}")
print(f"  member_parts (Mia Weber): {split_name_for_match('Mia Weber')}")

print("\n=== P. Steiner vs Laura Steiner ===")
print(f"  sender_parts: {split_name_for_match('P. Steiner')}")
print(f"  member_parts (Laura Steiner): {split_name_for_match('Laura Steiner')}")
print(f"  member_parts (Patrick Steiner): {split_name_for_match('Patrick Steiner')}")

print("\n=== N. Lehmann vs Nadine Lehmann ===")
print(f"  sender_parts: {split_name_for_match('N. Lehmann')}")
print(f"  member_parts (Nadine Lehmann): {split_name_for_match('Nadine Lehmann')}")

print("\n=== Baumann Kevin vs Kevin Baumann ===")
print(f"  sender_parts: {split_name_for_match('Baumann Kevin')}")
print(f"  member_parts (Kevin Baumann): {split_name_for_match('Kevin Baumann')}")

print("\n=== R. Kunz vs all members ===")
members = read_members('examples/members.csv')
for m in members:
    if match_name('R. Kunz', m['name']):
        print(f"  MATCH: {m['name']}")

print("\n=== Sammelkonto Kuchenverkauf vs all members ===")
for m in members:
    if match_name('Sammelkonto Kuchenverkauf', m['name']):
        print(f"  MATCH: {m['name']}")

print("\n=== Zimmermann vs all members ===")
for m in members:
    if match_name('Zimmermann', m['name']):
        print(f"  MATCH: {m['name']}")

print("\n=== Sabine Zimmermann vs all members ===")
for m in members:
    if match_name('Sabine Zimmermann', m['name']):
        print(f"  MATCH: {m['name']}")
