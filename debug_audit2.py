import csv

with open('acceptance/ds77/input/member_changes.csv') as f:
    reader = csv.DictReader(f)
    changes = list(reader)

print("Input changes order:")
for c in changes:
    print(f"  change_id={c['change_id']}, date={c['date']}")

def change_sort_key(c):
    cid = c['change_id']
    try:
        return (0, int(cid), c['date'])
    except ValueError:
        return (1, cid, c['date'])

changes.sort(key=change_sort_key)
print("\nAfter sorting by (change_id_num, date):")
for c in changes:
    print(f"  change_id={c['change_id']}, date={c['date']}")

print("\nExpected order (by date, then change_id):")
with open('acceptance/ds77/expected/audit.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        print(f"  date={row['date']}, change_id={row['change_id']}")
