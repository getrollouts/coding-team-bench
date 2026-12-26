#!/usr/bin/env python3
"""Club administration program - full version."""
import csv
import json
import os
import sys
import re
import math
from collections import defaultdict, OrderedDict
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
import xml.etree.ElementTree as ET
import io
import http.server
import socketserver
import unicodedata


def round2(val):
    d = Decimal(str(val))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))

def fmt(val):
    return f"{float(val):.2f}"

def normalize_name(name):
    s = name.lower()
    s = s.replace('\u00e4', 'ae').replace('\u00f6', 'oe').replace('\u00fc', 'ue').replace('\u00df', 'ss')
    s = unicodedata.normalize('NFD', s)
    s = \'\'.join(c for c in s if unicodedata.category(c) != \'Mn\')
    s = re.sub(r'[^a-z]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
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
            curr_row.append(min(prev_row[j + 1] + 1, curr_row[j] + 1, prev_row[j] + (c1 != c2)))
        prev_row = curr_row
    return prev_row[-1]

def parse_date(s):
    if not s or not s.strip():
        return None
    try:
        return datetime.strptime(s.strip(), \'%Y-%m-%d\').date()
    except Exception:
        return None

def parse_datetime(s):
    if not s or not s.strip():
        return None
    try:
        return datetime.strptime(s.strip(), \'%Y-%m-%dT%H:%M:%S\')
    except Exception:
        return None

def read_csv_file(path):
    if not os.path.exists(path):
        return []
    with open(path, \'r\', encoding=\'utf-8\') as f:
        return list(csv.DictReader(f))

def read_json_file(path):
    if not os.path.exists(path):
        return None
    with open(path, \'r\', encoding=\'utf-8\') as f:
        return json.load(f)

def write_csv_file(path, rows, fieldnames):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, \'w\', encoding=\'utf-8\', newline=\'\') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator=\'\n\')
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, \'\') for k in fieldnames})

def write_json_file(path, data):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, \'w\', encoding=\'utf-8\') as f:
        json.dump(data, f, indent=2)
        f.write(\'\n\')

def write_text_file(path, content):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, \'w\', encoding=\'utf-8\') as f:
        f.write(content)

def get_age(birth_date, on_date):
    if not birth_date:
        return 999
    age = on_date.year - birth_date.year
    if (on_date.month, on_date.day) < (birth_date.month, birth_date.day):
        age -= 1
    return age

def get_fee_class_for_day(member, eff_status, on_date, config):
    if eff_status == \'honorary\':
        return \'honorary\'
    if eff_status == \'passive\':
        return \'passive\'
    birth_date = parse_date(member.get(\'birth_date\', \'\'))
    age = get_age(birth_date, on_date) if birth_date else 999
    if age < 18:
        return \'youth\'
    if eff_status == \'student\':
        return \'student\'
    if eff_status == \'pensioner\' or age >= 65:
        return \'pensioner\'
    return \'adult\'

def get_effective_status_at(member, changes_by_member, on_date):
    status = member.get(\'_orig_status\', \'regular\')
    if member[\'member_id\'] in changes_by_member:
        for change in changes_by_member[member[\'member_id\']]:
            if change[\'field\'] == \'status\':
                change_date = parse_date(change.get(\'date\', \'\'))
                if change_date and change_date <= on_date:
                    status = change.get(\'new_value\', status)
    return status

def get_member_field_at(member, changes_by_member, field, on_date):
    val = member.get(field, \'\')
    if member[\'member_id\'] in changes_by_member:
        for change in changes_by_member[member[\'member_id\']]:
            if change[\'field\'] == field:
                change_date = parse_date(change.get(\'date\', \'\'))
                if change_date and change_date <= on_date:
                    val = change.get(\'new_value\', val)
    return val

def sort_items_by_r30(items):
    kind_order = {\'fee\': 0, \'event\': 1, \'return_fee\': 2, \'reminder_fee\': 3, \'credit\': 99}
    return sorted(items, key=lambda i: (int(i[\'year\']), kind_order.get(i[\'kind\'], 50), i.get(\'date\', \'\'), i.get(\'event_id\', \'\')))

