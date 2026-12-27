#!/usr/bin/env python3
"""Fix the club_admin.py file with all necessary patches."""
import re

with open('club_admin.py', 'r') as f:
    code = f.read()

# Fix 1: In the report.json generation, exclude members who joined after today
# Find the members_total counting section and fix it
old_report_code = '''        if not left or left > today:
            members_total += 1
            eff_status = get_eff_status(m, changes_by_member.get(mid, []), today)
            cls = get_fee_class(eff_status, m, today, fees_config)
            members_by_class[cls] += 1'''

new_report_code = '''        if joined and joined > today:
            continue
        if not left or left > today:
            members_total += 1
            eff_status = get_eff_status(m, changes_by_member.get(mid, []), today)
            cls = get_fee_class(eff_status, m, today, fees_config)
            members_by_class[cls] += 1'''

code = code.replace(old_report_code, new_report_code)

# Fix 2: Aggregate allocations by (booking_id, date, member_id, rule, item_year, item_kind)
# Replace the allocations output section
old_alloc_output = '''    alloc_output = sorted(list(all_allocations), key=lambda a: (a["date"], a["booking_id"], a["member_id"], a["item_year"], a["item_kind"]))
    write_csv_file(os.path.join(output_dir, "allocations.csv"), alloc_output, ["booking_id", "date", "member_id", "rule", "item_year", "item_kind", "amount"])'''

new_alloc_output = '''    # Aggregate allocations by (booking_id, date, member_id, rule, item_year, item_kind)
    alloc_groups = {}
    for a in all_allocations:
        key = (a["booking_id"], a["date"], a["member_id"], a["rule"], a["item_year"], a["item_kind"])
        if key in alloc_groups:
            alloc_groups[key]["amount"] = fmt(round2(float(alloc_groups[key]["amount"]) + float(a["amount"])))
        else:
            alloc_groups[key] = dict(a)
    alloc_output = sorted(alloc_groups.values(), key=lambda a: (a["date"], a["booking_id"], a["member_id"], a["rule"], a["item_year"], a["item_kind"]))
    write_csv_file(os.path.join(output_dir, "allocations.csv"), alloc_output, ["booking_id", "date", "member_id", "rule", "item_year", "item_kind", "amount"])'''

code = code.replace(old_alloc_output, new_alloc_output)

# Fix 3: In privacy access, remove _orig_* fields from member data
old_privacy_member = '''            member_data = dict(members[mid])'''
new_privacy_member = '''            member_data = {k: v for k, v in members[mid].items() if not k.startswith('_orig_')}'''
code = code.replace(old_privacy_member, new_privacy_member)

# Fix 4: In privacy open_items, add member_id field and remove event_id, format amounts properly
old_privacy_open_items = '''            open_items_data = [o for o in open_items.get(mid, []) if o["amount_open"] > 0]'''
new_privacy_open_items = '''            open_items_data = [{"member_id": mid, "year": str(o["year"]), "kind": o["kind"], "date": o["date"], "amount_original": fmt(o["amount_original"]), "amount_open": fmt(o["amount_open"])} for o in open_items.get(mid, []) if o["amount_open"] > 0]'''
code = code.replace(old_privacy_open_items, new_privacy_open_items)

# Fix 5: In privacy events, remove registered_at field
old_privacy_events = '''            event_data = [ep for ep in event_participants if ep["member_id"] == mid]'''
new_privacy_events = '''            event_data = [{k: v for k, v in ep.items() if k not in ('registered_at', 'event_dates')} for ep in event_participants if ep.get('member_id') == mid]'''
code = code.replace(old_privacy_events, new_privacy_events)

# Fix 6: In pain008.xml, use mandate IBAN instead of member IBAN
old_pain_iban = '''            lines.append(f'              <IBAN>{members[mid].get("iban", "")}</IBAN>')'''
new_pain_iban = '''            lines.append(f'              <IBAN>{mand_info.get("iban", "")}</IBAN>')'''
code = code.replace(old_pain_iban, new_pain_iban)

with open('club_admin.py', 'w') as f:
    f.write(code)

print("Patches applied successfully")

# Verify the patches
checks = [
    ("members joined after today", "if joined and joined > today:" in code),
    ("allocations aggregation", "alloc_groups" in code),
    ("privacy member _orig_ filter", "not k.startswith('_orig_')" in code),
    ("privacy open_items member_id", '"member_id": mid' in code and 'amount_open": fmt' in code),
    ("privacy events filter registered_at", "'registered_at'" in code and "not in" in code),
    ("pain008 mandate IBAN", 'mand_info.get("iban"' in code),
]

for name, ok in checks:
    print(f"  {'OK' if ok else 'FAIL'}: {name}")
