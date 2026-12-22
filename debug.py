#!/usr/bin/env python3
"""Debug script to analyze matching."""

import pandas as pd
import re
from datetime import datetime

members_df = pd.read_csv('examples/members.csv')
bank_df = pd.read_csv('examples/bank.csv')

def normalize_name(name):
    if pd.isna(name) or name == '':
        return ''
    name = str(name).strip()
    name = name.lower()
    name = name.replace('\u00fc', 'u').replace('\u00f6', 'o').replace('\u00e4', 'a')
    name = name.replace('\u00dc', 'U').replace('\u00d6', 'O').replace('\u00c4', 'A')
    name = re.sub(r'^(hr|fra|mr|mrs|ms|dr|prof)\.?\s*', '', name)
    name = re.sub(r'\s+', ' ', name).strip()
    return name

print("=== Member names (normalized) ===")
for _, m in members_df.iterrows():
    print(f"  {m['member_id']}: {m['name']} -> {normalize_name(m['name'])}")

print("\n=== Bank payments ===")
for _, b in bank_df.iterrows():
    print(f"  {b['date']}: {b['amount']:.2f} from '{b['sender']}' - '{b['reference']}'")

print("\n=== Testing name normalization ===")
test_names = ['S. Meier', 'Claudia Mueller', 'N. Lehmann', 'R. Kunz', 'Sammelskonto Kuchenverkauf', 'Hr. Weber', 'P. Steiner', 'Baumann Kevin', 'Zimmermann', 'Sabine Zimmermann']
for tn in test_names:
    print(f"  '{tn}' -> '{normalize_name(tn)}'")

print("\n=== Checking member M006 (Sandra Meier, pensioner) ===")
m006 = members_df[members_df['member_id'] == 'M006'].iloc[0]
print(f"  Name: {m006['name']}")
print(f"  Normalized: {normalize_name(m006['name'])}")
print(f"  Status: {m006['status']}")

print("\n=== Checking member M012 (Claudia Mueller) ===")
m012 = members_df[members_df['member_id'] == 'M012'].iloc[0]
print(f"  Name: {m012['name']}")
print(f"  Normalized: {normalize_name(m012['name'])}")

print("\n=== Checking member M024 (Nadine Lehmann) ===")
m024 = members_df[members_df['member_id'] == 'M024'].iloc[0]
print(f"  Name: {m024['name']}")
print(f"  Normalized: {normalize_name(m024['name'])}")

print("\n=== Checking fee calculations ===")
from datetime import datetime
FEE_YEAR_START = datetime(2026, 1, 1)
JUNE_CUTOFF = datetime(2026, 6, 30)

for _, m in members_df.iterrows():
    status = m['status'].strip().lower() if pd.notna(m['status']) else 'regular'
    joined = datetime.strptime(m['joined'], '%Y-%m-%d')
    late_join = joined > JUNE_CUTOFF
    
    if status == 'honorary':
        fee = 0
    elif status in ('student', 'pensioner'):
        fee = 80
    else:
        birth = datetime.strptime(m['birth_date'], '%Y-%m-%d')
        age = FEE_YEAR_START.year - birth.year
        if (FEE_YEAR_START.month, FEE_YEAR_START.day) < (birth.month, birth.day):
            age -= 1
        if age < 18:
            fee = 60
        else:
            fee = 120
    
    if late_join:
        fee *= 0.5
    
    print(f"  {m['member_id']}: {m['name']}, status={status}, joined={m['joined']}, late={late_join}, fee={fee}")

print("\n=== Family analysis ===")
for fid, group in members_df.groupby('family_id'):
    if pd.isna(fid) or fid == '':
        continue
    total = 0
    for _, m in group.iterrows():
        status = m['status'].strip().lower() if pd.notna(m['status']) else 'regular'
        joined = datetime.strptime(m['joined'], '%Y-%m-%d')
        late_join = joined > JUNE_CUTOFF
        if status == 'honorary':
            f = 0
        elif status in ('student', 'pensioner'):
            f = 80
        else:
            birth = datetime.strptime(m['birth_date'], '%Y-%m-%d')
            age = FEE_YEAR_START.year - birth.year
            if (FEE_YEAR_START.month, FEE_YEAR_START.day) < (birth.month, birth.day):
                age -= 1
            f = 60 if age < 18 else 120
        if late_join:
            f *= 0.5
        total += f
        print(f"    {m['member_id']}: {m['name']}, fee={f}")
    print(f"  Family {fid}: total={total}, cap=260")
