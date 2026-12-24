import csv

with open('acceptance/ds77/expected/audit.csv') as f:
    reader = csv.DictReader(f)
    print("Expected audit order:")
    for row in reader:
        print(f"  date={row['date']}, change_id={row['change_id']}, field={row['field']}")

print("\nMy output order:")
import subprocess
result = subprocess.run(['python3', 'club_admin.py', 'acceptance/ds77/input', '/tmp/audit_test'], capture_output=True, text=True)
with open('/tmp/audit_test/audit.csv') as f:
    reader = csv.DictReader(f)
    for row in reader:
        print(f"  date={row['date']}, change_id={row['change_id']}, field={row['field']}")
