with open('club_admin.py', 'r') as f:
    content = f.read()

# The issue is that base_status comes from members_data which has been updated
# We need to store the original status before changes

# Replace the get_status_at_date function
old = """    def get_status_at_date(member_id, d):
        base_status = members_data[member_id].get('status', 'regular')
        if member_id in status_changes:
            for change_date, new_status in reversed(status_changes[member_id]):
                if change_date <= d:
                    return new_status
        return base_status"""

new = """    def get_status_at_date(member_id, d):
        # Find the original status (before any changes)
        original_status = None
        for m in members:
            if m['member_id'] == member_id:
                original_status = m.get('status', 'regular')
                break
        if original_status is None:
            original_status = 'regular'
        
        if member_id in status_changes:
            # Find the latest status change on or before d
            latest_status = original_status
            for change_date, new_status in status_changes[member_id]:
                if change_date <= d:
                    latest_status = new_status
                else:
                    break
            return latest_status
        return original_status"""

content = content.replace(old, new)

with open('club_admin.py', 'w') as f:
    f.write(content)

print("Fixed status lookup")
