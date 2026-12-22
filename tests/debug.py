#!/usr/bin/env python3
import sys
sys.path.insert(0, '.')
from club_fees import *

# M012: Claudia Müller
m012 = [m for m in read_members('examples/members.csv') if m['member_id'] == 'M012'][0]
print(f"M012: {m012['name']}, fee={calculate_fee(m012)}")
print(f"  normalize: {normalize_for_match(m012['name'])}")

# Test matching "Claudia Mueller" to "Claudia Müller"
print(f"  match 'Claudia Mueller' to 'Claudia Müller': {match_name('Claudia Mueller', m012['name'])}")
print(f"  match 'C. Mueller' to 'Claudia Müller': {match_name('C. Mueller', m012['name'])}")

# M015: Urs Weber
m015 = [m for m in read_members('examples/members.csv') if m['member_id'] == 'M015'][0]
print(f"\nM015: {m015['name']}, fee={calculate_fee(m015)}")
print(f"  normalize: {normalize_for_match(m015['name'])}")
print(f"  match 'Hr. Weber' to 'Urs Weber': {match_name('Hr. Weber', m015['name'])}")
print(f"  match 'Weber' to 'Urs Weber': {match_name('Weber', m015['name'])}")

# M016: Mia Weber
m016 = [m for m in read_members('examples/members.csv') if m['member_id'] == 'M016'][0]
print(f"\nM016: {m016['name']}, fee={calculate_fee(m016)}")
print(f"  normalize: {normalize_for_match(m016['name'])}")
print(f"  birth_date: {m016['birth_date']}")

# Let's check the age calculation
from datetime import datetime
birth = datetime.strptime(m016['birth_date'], '%Y-%m-%d')
print(f"  birth: {birth}")
current_year = 2026
age = current_year - birth.year
print(f"  age (year diff): {age}")
birthday_this_year = datetime(current_year, birth.month, birth.day)
reference_date = datetime(current_year, 12, 31)
print(f"  birthday_this_year: {birthday_this_year}")
print(f"  reference_date: {reference_date}")
if birthday_this_year > reference_date:
    age -= 1
print(f"  age (adjusted): {age}")
