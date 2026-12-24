import csv

# Check ds11 credits_prev.csv
print("=== ds11 credits_prev.csv ===")
with open('acceptance/ds11/input/credits_prev.csv') as f:
    for row in csv.DictReader(f):
        print(row)

# Check expected credits.csv for ds11
print("\n=== ds11 expected credits.csv ===")
with open('acceptance/ds11/expected/credits.csv') as f:
    print(f.read())

# Check ds11 expected allocations for M3112
print("\n=== ds11 expected allocations for M3112 ===")
with open('acceptance/ds11/expected/allocations.csv') as f:
    for row in csv.DictReader(f):
        if row['member_id'] == 'M3112':
            print(row)

# Check ds22 credits_prev.csv
print("\n=== ds22 credits_prev.csv ===")
with open('acceptance/ds22/input/credits_prev.csv') as f:
    for row in csv.DictReader(f):
        print(row)

# Check expected credits.csv for ds22
print("\n=== ds22 expected credits.csv ===")
with open('acceptance/ds22/expected/credits.csv') as f:
    print(f.read())

# Check ds22 expected allocations for M5349
print("\n=== ds22 expected allocations for M5349 ===")
with open('acceptance/ds22/expected/allocations.csv') as f:
    for row in csv.DictReader(f):
        if row['member_id'] == 'M5349':
            print(row)

# Check ds33 credits_prev.csv
print("\n=== ds33 credits_prev.csv ===")
with open('acceptance/ds33/input/credits_prev.csv') as f:
    for row in csv.DictReader(f):
        print(row)

# Check expected credits.csv for ds33
print("\n=== ds33 expected credits.csv ===")
with open('acceptance/ds33/expected/credits.csv') as f:
    print(f.read())

# Check ds33 expected allocations for M6375
print("\n=== ds33 expected allocations for M6375 ===")
with open('acceptance/ds33/expected/allocations.csv') as f:
    for row in csv.DictReader(f):
        if row['member_id'] == 'M6375':
            print(row)

# Check ds33 expected allocations for M9104
print("\n=== ds33 expected allocations for M9104 ===")
with open('acceptance/ds33/expected/allocations.csv') as f:
    for row in csv.DictReader(f):
        if row['member_id'] == 'M9104':
            print(row)
