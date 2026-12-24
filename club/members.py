"""Member management: apply changes, detect duplicates (T02, T03)."""
import re
import unicodedata
from typing import List, Dict, Tuple, Optional

from club.data import Member, Change, RejectedChange, AuditEntry, Duplicate


def normalize_name(name: str) -> str:
    """Normalize a name for comparison (R-11).
    
    Rules:
    - Lower case
    - ä -> ae, ö -> oe, ü -> ue, ß -> ss
    - Remove accents (é -> e)
    - Replace every character except a-z with a space
    - Collapse spaces
    - No leading or trailing space
    """
    if not name:
        return ""
    
    # Convert to lowercase
    result = name.lower()
    
    # Replace German umlauts and eszett
    result = result.replace('ä', 'ae')
    result = result.replace('ö', 'oe')
    result = result.replace('ü', 'ue')
    result = result.replace('ß', 'ss')
    
    # Remove accents
    result = unicodedata.normalize('NFD', result)
    result = ''.join(c for c in result if unicodedata.category(c) != 'Mn')
    
    # Replace every character except a-z with a space
    result = ''.join(c if c in 'abcdefghijklmnopqrstuvwxyz ' else ' ' for c in result)
    
    # Collapse spaces and strip
    result = re.sub(r' +', ' ', result).strip()
    
    return result


def levenshtein_distance(s1: str, s2: str) -> int:
    """Compute the Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    
    if len(s2) == 0:
        return len(s1)
    
    previous_row = list(range(len(s2) + 1))
    
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    
    return previous_row[-1]


def member_to_dict(member):
    """Convert a Member to a mutable dictionary."""
    return {
        'member_id': member.member_id,
        'first_name': member.first_name,
        'last_name': member.last_name,
        'birth_date': member.birth_date,
        'street': member.street,
        'zip': member.zip,
        'city': member.city,
        'email': member.email,
        'iban': member.iban,
        'family_id': member.family_id,
        'status': member.status,
        'joined': member.joined,
        'left': member.left
    }


def dict_to_member(d):
    """Convert a dictionary back to a Member."""
    return Member(
        member_id=d['member_id'],
        first_name=d['first_name'],
        last_name=d['last_name'],
        birth_date=d['birth_date'],
        street=d['street'],
        zip=d['zip'],
        city=d['city'],
        email=d['email'],
        iban=d['iban'],
        family_id=d['family_id'],
        status=d['status'],
        joined=d['joined'],
        left=d['left']
    )


def apply_changes(members: List[Member], changes: List[Change], today: str) -> Tuple[List[Member], List[AuditEntry], List[RejectedChange]]:
    """Apply member changes to the members list (R-10, R-13).
    
    Rules:
    - Changes with date <= today are applied; later changes are ignored.
    - Changes are applied in order of date, then change_id.
    - field is one of the columns of members.csv except member_id.
    - field = status: changes the status from date on (old status applies until day before).
    - For all other fields, only the value after all changes counts.
    - field = left: sets the leaving date.
    - Empty new_value clears the field.
    - Unknown member: rejected with reason 'unknown_member'.
    - Unknown field (or member_id): rejected with reason 'unknown_field'.
    - Every applied change produces an audit line.
    """
    VALID_MEMBER_FIELDS = {
        'first_name', 'last_name', 'birth_date', 'street', 'zip', 'city',
        'email', 'iban', 'family_id', 'status', 'joined', 'left'
    }
    
    # Build a dict of member_id -> index in members list
    member_indices = {m.member_id: i for i, m in enumerate(members)}
    
    # Filter and sort changes: only those with date <= today, sorted by (date, change_id)
    applicable_changes = [c for c in changes if c.date <= today]
    applicable_changes.sort(key=lambda c: (c.date, c.change_id))
    
    audit_entries: List[AuditEntry] = []
    rejected_changes: List[RejectedChange] = []
    
    # For non-status fields, we need to track the final value
    # For status, we need to track status changes over time
    
    # First pass: collect all applied changes per member
    # For status: track the sequence of status changes
    # For other fields: track the final value and the first audit entry
    
    # We'll process changes in order, updating members in place
    # For status: the old_value in audit should be the value before this change
    # For other fields: the old_value should be the original value from members.csv
    
    # To properly handle status changes, we need to track the current status
    # For non-status fields, we need the original value from the initial members list
    
    # Store original values for each member
    original_values = {}
    for m in members:
        original_values[m.member_id] = {
            'first_name': m.first_name,
            'last_name': m.last_name,
            'birth_date': m.birth_date,
            'street': m.street,
            'zip': m.zip,
            'city': m.city,
            'email': m.email,
            'iban': m.iban,
            'family_id': m.family_id,
            'status': m.status,
            'joined': m.joined,
            'left': m.left
        }
    
    # Current values (will be updated as we apply changes)
    current_values = {}
    for m in members:
        current_values[m.member_id] = {
            'first_name': m.first_name,
            'last_name': m.last_name,
            'birth_date': m.birth_date,
            'street': m.street,
            'zip': m.zip,
            'city': m.city,
            'email': m.email,
            'iban': m.iban,
            'family_id': m.family_id,
            'status': m.status,
            'joined': m.joined,
            'left': m.left
        }
    
    for change in applicable_changes:
        change_id = change.change_id
        change_date = change.date
        member_id = change.member_id
        field = change.field
        new_value = change.new_value
        
        # Check if member exists
        if member_id not in member_indices:
            rejected_changes.append(RejectedChange(
                change_id=change_id,
                member_id=member_id,
                field=field,
                reason='unknown_member'
            ))
            continue
        
        # Check if field is valid
        if field not in VALID_MEMBER_FIELDS:
            rejected_changes.append(RejectedChange(
                change_id=change_id,
                member_id=member_id,
                field=field,
                reason='unknown_field'
            ))
            continue
        
        # Get old value
        old_value = current_values[member_id].get(field, '')
        
        # Apply the change
        if field == 'status':
            # For status, the new status applies from the change date onward
            # Old status applies until the day before
            current_values[member_id][field] = new_value
        elif field == 'left':
            # For left, set the leaving date
            current_values[member_id][field] = new_value
        else:
            # For all other fields, only the final value after all changes counts
            # We still log the audit entry with the old value at time of change
            current_values[member_id][field] = new_value
        
        # Log audit entry
        audit_entries.append(AuditEntry(
            date=change_date,
            change_id=change_id,
            member_id=member_id,
            field=field,
            old_value=old_value,
            new_value=new_value
        ))
    
    # Update the members list with the current values
    for i, m in enumerate(members):
        vals = current_values[m.member_id]
        members[i] = Member(
            member_id=m.member_id,
            first_name=vals['first_name'],
            last_name=vals['last_name'],
            birth_date=vals['birth_date'],
            street=vals['street'],
            zip=vals['zip'],
            city=vals['city'],
            email=vals['email'],
            iban=vals['iban'],
            family_id=vals['family_id'],
            status=vals['status'],
            joined=vals['joined'],
            left=vals['left']
        )
    
    return members, audit_entries, rejected_changes


def detect_duplicates(members: List[Member]) -> List[Duplicate]:
    """Detect probable duplicate members (R-12).
    
    Two members are probable duplicates if:
    (a) they have the same email (case-insensitive, not empty), or
    (b) the same birth date and the Levenshtein distance between their 
        normalised "first_name last_name" is at most 2.
    
    email wins if both apply.
    member_id_a < member_id_b.
    Sorted by member_id_a, member_id_b.
    """
    duplicates: List[Duplicate] = []
    n = len(members)
    
    # Track which pairs we've already found
    found_pairs = set()
    
    for i in range(n):
        for j in range(i + 1, n):
            m1 = members[i]
            m2 = members[j]
            
            # Ensure member_id_a < member_id_b
            if m1.member_id > m2.member_id:
                m1, m2 = m2, m1
            
            pair_key = (m1.member_id, m2.member_id)
            if pair_key in found_pairs:
                continue
            
            reason = None
            
            # Check (a): same email (case-insensitive, not empty)
            email1 = m1.email.strip().lower() if m1.email else ''
            email2 = m2.email.strip().lower() if m2.email else ''
            if email1 and email2 and email1 == email2:
                reason = 'email'
            
            # Check (b): same birth date and Levenshtein distance <= 2
            if reason is None and m1.birth_date == m2.birth_date:
                name1 = normalize_name(f"{m1.first_name} {m1.last_name}")
                name2 = normalize_name(f"{m2.first_name} {m2.last_name}")
                if levenshtein_distance(name1, name2) <= 2:
                    reason = 'name_birth'
            
            if reason:
                found_pairs.add(pair_key)
                duplicates.append(Duplicate(
                    member_id_a=m1.member_id,
                    member_id_b=m2.member_id,
                    reason=reason
                ))
    
    # Sort by member_id_a, then member_id_b
    duplicates.sort(key=lambda d: (d.member_id_a, d.member_id_b))
    
    return duplicates
