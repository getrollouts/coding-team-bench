# Read the current file
with open('club_admin.py', 'r') as f:
    content = f.read()

# Revert: use _initial_status but also check current status
old_code = '''def compute_fee_class_for_day(m, day, fc, status_history=None):
    # Use current status from member record (after applying changes)
    # unless status_history is provided (for historical date queries)
    st = m.get("status", "")
    if status_history:
        for sh in status_history:
            if sh["member_id"] == m["member_id"] and sh["field"] == "status":
                sc_date = parse_date(sh["date"])
                if sc_date is not None and sc_date <= day:
                    st = sh["new_value"]'''

new_code = '''def compute_fee_class_for_day(m, day, fc, status_history=None):
    st = m.get("_initial_status", "")
    if status_history:
        for sh in status_history:
            if sh["member_id"] == m["member_id"] and sh["field"] == "status":
                sc_date = parse_date(sh["date"])
                if sc_date is not None and sc_date <= day:
                    st = sh["new_value"]
    else:
        # No status_history provided - use current status from member record
        st = m.get("status", st)'''

content = content.replace(old_code, new_code)

# Write the modified file
with open('club_admin.py', 'w') as f:
    f.write(content)

print("Fix_report2 applied successfully")
