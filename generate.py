import textwrap

code = textwrap.dedent("""\
#!/usr/bin/env python3
\"\"\"Club administration program - Full version.\"\"\"

import sys
import os
import json
import csv
import re
import math
from collections import defaultdict, OrderedDict
from datetime import datetime, date, timedelta
from decimal import Decimal, ROUND_HALF_UP
import xml.etree.ElementTree as ET

def round2(x):
    d = Decimal(str(x))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))

def format_amount(x):
    return f"{x:.2f}"

def normalize_text(s):
    if not s:
        return ""
    s = s.lower()
    s = s.replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue').replace('ß', 'ss')
    import unicodedata
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = re.sub(r'[^a-z]', ' ', s)
    s = re.sub(r' +', ' ', s).strip()
    return s

def levenshtein(s1, s2):
    if len(s1) < len(s2):
        return levenshtein(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = prev_row[j + 1] + n    prev_row = curr_row
    return prev_row[-1]

def parse_date(s):
    if not s or s == '':
        return None
    try:
        return datetime.strptime(s.strip(), '%Y-%m-%d').date()
    except:
        return None

def parse_datetime(s):
    if not s or s == '':
        return None
    try:
        return datetime.strptime(s.strip(), '%Y-%m-%dT%H:%M:%S')
    except:
        try:
            return datetime.strptime(s.strip(), '%Y-%m-%d %H:%M:%S')
        except:
            return None

def read_csv_file(path):
    rows = []
    if not os.path.exists(path):
        return rows
    with open(path, 'r', encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows

def write_csv_file(path, rows, fieldnames=None):
    if not rows:
        return
    if fieldnames is None:
        fieldnames = list(rows[0].keys())
    with open(path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator='\\n')
        writer.writeheader()
        for row in rows:
            writer.writerow(row)

def write_json_file(path, data):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\\n')
""")

with open('club_admin.py', 'w') as f:
    f.write(code)
print('Base written')
