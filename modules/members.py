"""Members module: loading, changing, normalizing, deduplicating."""
import re
import unicodedata
import pandas as pd


def normalize_name(name):
    """Normalize a name for comparison (R-11)."""
    if not name or not isinstance(name, str):
        return ""
    s = name.lower()
    s = s.replace('\u00e4', 'ae').replace('\u00f6', 'oe').replace('\u00fc', 'ue')
    s = s.replace('\u00df', 'ss')
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = re.sub(r'[^a-z]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def levenshtein_distance(s1, s2):
    """Compute Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = prev_row[j + 1] + 1
            deletions = curr_row[j] + 1
            substitutions = prev_row[j] + (c1 != c2)
            curr_row.append(min(insertions, deletions, substitutions))
        prev_row = curr_row
    return prev_row[-1]


def safe_str(val):
    """Convert a value to string safely."""
    if val is None or (isinstance(val, float) and val != val):
        return ''
    return str(val)


def is_valid_email(email):
    """R-14: Check if email contains '@' and '.' after '@'."""
    if not email or not isinstance(email, str):
        return False
    email = email.strip()
    if '@' not in email:
        return False
    parts = email.split('@')
    if len(parts) != 2:
        return False
    domain = parts[1]
    if '.' not in domain:
        return False
    return True


def is_valid_iban(iban):
    """R-15: Check if IBAN starts with CH or LI and has 16+ chars."""
    if not iban or not isinstance(iban, str):
        return False
    iban = iban.strip()
    if len(iban) < 16:
        return False
    if not (iban.startswith('CH') or iban.startswith('LI')):
        return False
    return True


def is_valid_zip(zip_code):
    """R-16: ZIP is exactly 4 digits."""
    if not zip_code or not isinstance(zip_code, str):
        return False
    return bool(re.match(r'^\d{4}$', zip_code.strip()))


def is_valid_status(status):
    """R-17: Check if status is a valid value."""
    valid = {'regular', 'student', 'pensioner', 'honorary'}
    if not status or not isinstance(status, str):
        return True  # empty is valid (becomes regular)
    return status.strip() in valid


def is_valid_date_or_empty(date_str):
    """R-18: Check if date is YYYY-MM-DD or empty."""
    if not date_str or not isinstance(date_str, str):
        return True  # empty is valid
    date_str = date_str.strip()
    return bool(re.match(r'^\d{4}-\d{2}-\d{2}$', date_str))


def is_valid_change_field(field):
    """R-30: Check if field is a valid changeable field."""
    valid_fields = {'status', 'first_name', 'last_name', 'birth_date', 'street',
                    'zip', 'city', 'email', 'iban', 'family_id', 'joined', 'left'}
    return field in valid_fields


def load_members(path):
    """Load members from CSV file."""
    df = pd.read_csv(path, dtype=str)
    df = df.fillna('')
    return df


def load_changes(path):
    """Load member changes from CSV file."""
    try:
        df = pd.read_csv(path, dtype=str)
        if df.empty or len(df) == 0:
            return pd.DataFrame(columns=['change_id', 'date', 'member_id', 'field', 'new_value'])
        df = df.fillna('')
        return df
    except Exception:
        return pd.DataFrame(columns=['change_id', 'date', 'member_id', 'field', 'new_value'])


def apply_changes(members, changes, today):
    """Apply member changes to the members DataFrame (R-10)."""
    members = members.copy()
    audit_lines = []
    rejected = []
    
    member_ids = set(members['member_id'].tolist())
    valid_fields = set(members.columns) - {'member_id'}
    
    if not changes.empty:
        changes = changes.sort_values(by=['date', 'change_id']).reset_index(drop=True)
    
    deleted_members = set()
    
    for _, change in changes.iterrows():
        change_id = safe_str(change['change_id'])
        change_date = safe_str(change['date'])
        member_id = safe_str(change['member_id'])
        field = safe_str(change['field'])
        new_value = safe_str(change['new_value'])
        
        if change_date > today:
            continue
        
        if member_id not in member_ids:
            rejected.append({
                'change_id': change_id,
                'member_id': member_id,
                'field': field,
                'reason': 'unknown_member'
            })
            continue
        
        if field not in valid_fields:
            rejected.append({
                'change_id': change_id,
                'member_id': member_id,
                'field': field,
                'reason': 'unknown_field'
            })
            continue
        
        mask = members['member_id'] == member_id
        old_value = safe_str(members.loc[mask, field].values[0]) if mask.any() else ''
        
        if field == 'status':
            if not is_valid_status(new_value):
                rejected.append({
                    'change_id': change_id,
                    'member_id': member_id,
                    'field': field,
                    'reason': 'invalid_value'
                })
                continue
            members.loc[mask, field] = new_value
        elif field == 'left':
            members.loc[mask, field] = new_value
            if new_value:
                deleted_members.add(member_id)
        else:
            members.loc[mask, field] = new_value
        
        audit_lines.append({
            'date': change_date,
            'change_id': change_id,
            'member_id': member_id,
            'field': field,
            'old_value': old_value,
            'new_value': new_value
        })
    
    return members, audit_lines, rejected, deleted_members


def find_duplicates(members):
    """Find probable duplicates (R-12, R-14, R-15, R-19)."""
    duplicates = []
    member_list = members.to_dict('records')
    
    # Track which pairs are already flagged
    flagged_pairs = set()
    
    # R-14: Duplicate emails
    email_map = {}
    for m in member_list:
        email = safe_str(m.get('email', ''))
        if email and email.strip():
            norm_email = email.lower().strip()
            if norm_email not in email_map:
                email_map[norm_email] = []
            email_map[norm_email].append(m['member_id'])
    
    for norm_email, ids in email_map.items():
        if len(ids) > 1:
            for i in range(len(ids)):
                for j in range(i + 1, len(ids)):
                    a, b = sorted([ids[i], ids[j]])
                    key = (a, b)
                    flagged_pairs.add(key)
                    duplicates.append({'member_id_a': a, 'member_id_b': b, 'reason': 'email'})
    
    # R-15: Duplicate IBANs
    iban_map = {}
    for m in member_list:
        iban = safe_str(m.get('iban', ''))
        if iban and iban.strip():
            norm_iban = iban.strip()
            if norm_iban not in iban_map:
                iban_map[norm_iban] = []
            iban_map[norm_iban].append(m['member_id'])
    
    for norm_iban, ids in iban_map.items():
        if len(ids) > 1:
            for i in range(len(ids)):
                for j in range(i + 1, len(ids)):
                    a, b = sorted([ids[i], ids[j]])
                    key = (a, b)
                    flagged_pairs.add(key)
                    duplicates.append({'member_id_a': a, 'member_id_b': b, 'reason': 'iban'})
    
    # R-19: Same normalized name + birth_date (name_birth)
    for i in range(len(member_list)):
        for j in range(i + 1, len(member_list)):
            m1 = member_list[i]
            m2 = member_list[j]
            name1 = normalize_name(safe_str(m1.get('first_name', '')) + ' ' + safe_str(m1.get('last_name', '')))
            name2 = normalize_name(safe_str(m2.get('first_name', '')) + ' ' + safe_str(m2.get('last_name', '')))
            bd1 = safe_str(m1.get('birth_date', ''))
            bd2 = safe_str(m2.get('birth_date', ''))
            
            if name1 and name2 and bd1 == bd2 and levenshtein_distance(name1, name2) <= 2:
                a, b = sorted([m1['member_id'], m2['member_id']])
                key = (a, b)
                if key not in flagged_pairs:
                    flagged_pairs.add(key)
                    duplicates.append({'member_id_a': a, 'member_id_b': b, 'reason': 'name_birth'})
    
    
    return duplicates


def anonymize_deleted(members, deleted_ids, today=''):
    """Anonymize deleted members (R-91)."""
    members = members.copy()
    audit_lines = []
    
    for member_id in sorted(deleted_ids):
        mask = members['member_id'] == member_id
        if mask.any():
            for field in ['first_name', 'last_name', 'street', 'zip', 'city', 'email', 'iban']:
                members.loc[mask, field] = 'deleted'
            members.loc[mask, 'birth_date'] = 'deleted'
            if today:
                members.loc[mask, 'left'] = today
            
            audit_lines.append({
                'date': today,
                'change_id': '',
                'member_id': member_id,
                'field': '*',
                'old_value': '',
                'new_value': 'deleted'
            })
    
    return members, audit_lines
