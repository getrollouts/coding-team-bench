#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')
from club_fees import *

# Test specific cases
print("S. Meier vs Sandra Meier:")
print(f"  sender_parts: {split_name_for_match('S. Meier')}")
print(f"  member_parts: {split_name_for_match('Sandra Meier')}")
print(f"  match: {match_name('S. Meier', 'Sandra Meier')}")

print("\nP. Steiner vs Patrick Steiner:")
print(f"  sender_parts: {split_name_for_match('P. Steiner')}")
print(f"  member_parts: {split_name_for_match('Patrick Steiner')}")
print(f"  match: {match_name('P. Steiner', 'Patrick Steiner')}")

print("\nN. Lehmann vs Nadine Lehmann:")
print(f"  sender_parts: {split_name_for_match('N. Lehmann')}")
print(f"  member_parts: {split_name_for_match('Nadine Lehmann')}")
print(f"  match: {match_name('N. Lehmann', 'Nadine Lehmann')}")

print("\nHr. Weber vs Urs Weber:")
print(f"  sender_parts: {split_name_for_match('Hr. Weber')}")
print(f"  member_parts: {split_name_for_match('Urs Weber')}")
print(f"  match: {match_name('Hr. Weber', 'Urs Weber')}")

print("\nwords_similar('p.', 'patrick'):")
print(f"  {words_similar('p.', 'patrick')}")
print(f"words_similar('s.', 'sandra'):")
print(f"  {words_similar('s.', 'sandra')}")
print(f"words_similar('n.', 'nadine'):")
print(f"  {words_similar('n.', 'nadine')}")
print(f"words_similar('weber', 'urs'):")
print(f"  {words_similar('weber', 'urs')}")
