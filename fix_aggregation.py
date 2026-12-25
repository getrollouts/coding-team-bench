with open("main.py", "r") as f:
    content = f.read()

old_line = "    alloc_fields = ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount']
    write_csv_file(os.path.join(output_dir, 'allocations.csv'), allocations_out, alloc_fields)"

new_code = """    # Aggregate allocations: one row per (booking_id, date, member_id, rule, item_year, item_kind)
    from collections import defaultdict
    alloc_agg = defaultdict(float)
    alloc_keys = []
    seen_keys = set()
    for a in allocations_out:
        key = (a['booking_id'], a['date'], a['member_id'], a['rule'], a['item_year'], a['item_kind'])
        if key not in seen_keys:
            seen_keys.add(key)
            alloc_keys.append(key)
        alloc_agg[key] += float(a['amount'])
    
    aggregated_allocs = []
    for key in alloc_keys:
        aggregated_allocs.append({
            'booking_id': key[0],
            'date': key[1],
            'member_id': key[2],
            'rule': key[3],
            'item_year': key[4],
            'item_kind': key[5],
            'amount': f"{alloc_agg[key]:.2f}",
        })
    
    alloc_fields = ['booking_id', 'date', 'member_id', 'rule', 'item_year', 'item_kind', 'amount']
    write_csv_file(os.path.join(output_dir, 'allocations.csv'), aggregated_allocs, alloc_fields)"""

if old_line in content:
    content = content.replace(old_line, new_code)
    with open("main.py", "w") as f:
        f.write(content)
    print("Successfully replaced allocations writing")
else:
    print("ERROR: Could not find the old line")
