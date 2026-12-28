"""Main entry point for the club administration program."""
import json
import os
import sys
import pandas as pd
from datetime import date

from modules.members import (
    load_members, load_changes, apply_changes, find_duplicates,
    anonymize_deleted, normalize_name, levenshtein_distance
)
from modules.fees import (
    load_discounts, compute_half_fees, apply_discounts, apply_family_cap
)
from modules.output import write_csv


def main():
    if len(sys.argv) < 3:
        print("Usage: python main.py <input_dir> <output_dir>", file=sys.stderr)
        sys.exit(2)
    
    input_dir = sys.argv[1]
    output_dir = sys.argv[2]
    
    # Check required files
    config_path = os.path.join(input_dir, 'config.json')
    members_path = os.path.join(input_dir, 'members.csv')
    
    if not os.path.exists(config_path):
        print("Error: config.json not found", file=sys.stderr)
        sys.exit(2)
    if not os.path.exists(members_path):
        print("Error: members.csv not found", file=sys.stderr)
        sys.exit(2)
    
    # Read config
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    year = config['year']
    today = config['today']
    
    # Read original members (before changes)
    original_members = load_members(members_path)
    
    # Read and apply changes
    changes_path = os.path.join(input_dir, 'member_changes.csv')
    if os.path.exists(changes_path):
        changes = load_changes(changes_path)
    else:
        changes = pd.DataFrame(columns=['change_id', 'date', 'member_id', 'field', 'new_value'])
    
    members, audit_lines, rejected, deleted_ids = apply_changes(original_members, changes, today)
    
    # Write F-01: members_current.csv (all members including former members, no anonymization)
    members_columns = ['member_id', 'first_name', 'last_name', 'birth_date', 'street',
                       'zip', 'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left']
    members_out = members[members_columns].copy()
    write_csv(os.path.join(output_dir, 'members_current.csv'), members_out, members_columns)
    
    # Write F-03: rejected_changes.csv
    rejected_columns = ['change_id', 'member_id', 'field', 'reason']
    rejected_df = pd.DataFrame(rejected, columns=rejected_columns)
    write_csv(os.path.join(output_dir, 'rejected_changes.csv'), rejected_df, rejected_columns)
    
    # Write F-04: audit.csv
    audit_columns = ['date', 'change_id', 'member_id', 'field', 'old_value', 'new_value']
    audit_df = pd.DataFrame(audit_lines, columns=audit_columns)
    write_csv(os.path.join(output_dir, 'audit.csv'), audit_df, audit_columns)
    
    # Find duplicates (F-02)
    duplicates = find_duplicates(members)
    dup_columns = ['member_id_a', 'member_id_b', 'reason']
    dup_df = pd.DataFrame(duplicates, columns=dup_columns)
    write_csv(os.path.join(output_dir, 'duplicates.csv'), dup_df, dup_columns)
    
    # Compute fees (F-10)
    discounts_path = os.path.join(input_dir, 'discounts.csv')
    if os.path.exists(discounts_path):
        discounts = load_discounts(discounts_path)
    else:
        discounts = {}
    
    # Build fee rows using original members (before changes) for correct fee class
    fee_rows = []
    for _, member_row in original_members.iterrows():
        member = member_row.to_dict()
        half_fees = compute_half_fees(member, changes, year, config, today)
        fee_rows.append({
            'member_id': member['member_id'],
            'family_id': member.get('family_id', ''),
            'birth_date': member.get('birth_date', ''),
            'year': year,
            'class_h1': half_fees['class_h1'],
            'class_h2': half_fees['class_h2'],
            'fee_h1': half_fees['fee_h1'],
            'fee_h2': half_fees['fee_h2'],
            'discount': 0.00,
            'family_reduction': 0.00,
            'fee': 0.00,
        })
    
    fees_df = pd.DataFrame(fee_rows)
    
    # Apply discounts (R-22)
    fees_df = apply_discounts(fees_df, discounts, year)
    
    # Apply family cap (R-23)
    fees_df = apply_family_cap(fees_df, config)
    
    # Filter: only members who owe at least one half (honorary with 0.00 too)
    fee_mask = (fees_df['fee_h1'] > 0) | (fees_df['fee_h2'] > 0)
    fees_df = fees_df[fee_mask].copy()
    
    # Also include honorary members with 0.00
    honorary_mask = members['status'] == 'honorary'
    honorary_ids = set(members.loc[honorary_mask, 'member_id'].tolist())
    for mid in honorary_ids:
        if mid not in set(fees_df['member_id']):
            fees_df = pd.concat([fees_df, pd.DataFrame([{
                'member_id': mid,
                'family_id': '',
                'birth_date': '',
                'year': year,
                'class_h1': 'honorary',
                'class_h2': 'honorary',
                'fee_h1': 0.00,
                'fee_h2': 0.00,
                'discount': 0.00,
                'family_reduction': 0.00,
                'fee': 0.00,
            }])])
    
    # Sort by member_id
    fees_df = fees_df.sort_values('member_id').reset_index(drop=True)
    
    fee_columns = ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
                   'discount', 'family_reduction', 'fee']
    write_csv(os.path.join(output_dir, 'fees.csv'), fees_df, fee_columns)
    
    print(f"Processing complete. Output written to {output_dir}")


if __name__ == '__main__':
    main()
