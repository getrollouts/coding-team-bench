"""Privacy request processing for the club administration system.

Implements T15:
- T15: Process privacy requests, produce privacy_log.csv and privacy files
"""

import json
import os
from typing import List, Dict, Any, Optional

from clubadmin.output import format_amount


def process_privacy_requests(members: List[Dict[str, str]],
                             privacy_requests: List[Dict[str, str]],
                             audit: List[Dict[str, str]],
                             fees: List[Dict[str, str]],
                             allocations: List[Dict[str, str]],
                             open_items: List[Dict[str, str]],
                             reminders: List[Dict[str, str]],
                             participants: List[Dict[str, str]],
                             config: Dict[str, Any]) -> tuple:
    """Process privacy requests.

    R-90: Access requests create privacy files.
    R-91: Delete requests anonymize member data.

    Args:
        members: List of current member dictionaries.
        privacy_requests: List of privacy request dictionaries.
        audit: List of audit entry dictionaries.
        fees: List of fee dictionaries.
        allocations: List of allocation dictionaries.
        open_items: List of open item dictionaries.
        reminders: List of reminder dictionaries.
        participants: List of event participant dictionaries.
        config: Configuration dictionary.

    Returns:
        A tuple of (privacy_log, privacy_files, updated_members, updated_audit):
        - privacy_log: List of privacy log entry dicts
        - privacy_files: Dict of member_id -> privacy file content
        - updated_members: Updated member list with anonymized deleted members
        - updated_audit: Updated audit list with deletion entries
    """
    # Sort privacy requests by date, then request_id
    sorted_requests = sorted(privacy_requests, key=lambda r: (r['date'], r['request_id']))
    
    # Build lookup maps
    members_by_id = {m['member_id']: m for m in members}
    
    # Track open items and credits per member
    open_items_by_member = {}
    for item in open_items:
        mid = item['member_id']
        if mid not in open_items_by_member:
            open_items_by_member[mid] = []
        open_items_by_member[mid].append(item)
    
    # Track credits per member (from allocations with item_kind='credit')
    credits_by_member = {}
    for alloc in allocations:
        if alloc.get('item_kind') == 'credit':
            mid = alloc['member_id']
            if mid not in credits_by_member:
                credits_by_member[mid] = 0.0
            try:
                credits_by_member[mid] += float(alloc['amount'])
            except (ValueError, TypeError):
                pass
    
    # Track deleted members (for result='deleted' in privacy_log)
    deleted_members = set()
    
    privacy_log = []
    privacy_files = {}
    updated_audit = list(audit)  # copy
    
    for req in sorted_requests:
        request_id = req['request_id']
        req_date = req['date']
        member_id = req['member_id']
        req_type = req['type']
        
        # Check if member exists
        if member_id not in members_by_id:
            privacy_log.append({
                'request_id': request_id,
                'date': req_date,
                'member_id': member_id,
                'type': req_type,
                'result': 'unknown_member'
            })
            continue
        
        # Check if already deleted
        if member_id in deleted_members:
            privacy_log.append({
                'request_id': request_id,
                'date': req_date,
                'member_id': member_id,
                'type': req_type,
                'result': 'deleted'
            })
            continue
        
        member = members_by_id[member_id]
        
        if req_type == 'delete':
            # R-91: Delete request
            # Check if member has left
            left_date = member.get('left', '')
            if not left_date or left_date > req_date:
                # Member is still active
                privacy_log.append({
                    'request_id': request_id,
                    'date': req_date,
                    'member_id': member_id,
                    'type': req_type,
                    'result': 'refused_member_active'
                })
                continue
            
            # Check if member has open items
            member_open_items = open_items_by_member.get(member_id, [])
            has_open_items = any(float(item.get('amount_open', 0)) > 0 for item in member_open_items)
            
            # Check if member has credit
            member_credit = credits_by_member.get(member_id, 0.0)
            
            if has_open_items or member_credit > 0:
                privacy_log.append({
                    'request_id': request_id,
                    'date': req_date,
                    'member_id': member_id,
                    'type': req_type,
                    'result': 'refused_open_items'
                })
                continue
            
            # Anonymize the member
            member['first_name'] = 'deleted'
            member['last_name'] = ''
            member['street'] = ''
            member['zip'] = ''
            member['city'] = ''
            member['email'] = ''
            member['iban'] = ''
            
            deleted_members.add(member_id)
            
            # Add deletion audit entry (F-04)
            updated_audit.append({
                'date': req_date,
                'change_id': request_id,
                'member_id': member_id,
                'field': '*',
                'old_value': '',
                'new_value': 'deleted'
            })
            
            privacy_log.append({
                'request_id': request_id,
                'date': req_date,
                'member_id': member_id,
                'type': req_type,
                'result': 'done'
            })
        
        elif req_type == 'access':
            # R-90: Access request
            # Build privacy file
            member_data = dict(member)
            
            # Get changes for this member from audit
            member_changes = []
            for a in audit:
                if a['member_id'] == member_id:
                    member_changes.append(a)
            
            # Get fees for this member (format like CSV output)
            member_fees = []
            for f in fees:
                if f['member_id'] == member_id:
                    formatted = dict(f)
                    formatted['fee'] = format_amount(float(f.get('fee', 0)))
                    member_fees.append(formatted)
            
            # Get allocations for this member (format amounts and year)
            member_allocations = []
            for a in allocations:
                if a['member_id'] == member_id:
                    formatted = dict(a)
                    formatted['amount'] = format_amount(float(a.get('amount', 0)))
                    formatted['item_year'] = str(a.get('item_year', ''))
                    member_allocations.append(formatted)
            
            # Get open items for this member (format like CSV output)
            member_open = []
            for item in open_items:
                if item['member_id'] == member_id:
                    formatted = {
                        'member_id': item['member_id'],
                        'year': str(item['year']),
                        'kind': item['kind'],
                        'date': item['date'],
                        'amount_original': format_amount(float(item['amount_original'])),
                        'amount_open': format_amount(float(item['amount_open'])),
                    }
                    member_open.append(formatted)
            
            # Get reminders for this member
            member_reminders = [r for r in reminders if r['member_id'] == member_id]
            
            # Get events for this member
            member_events = [p for p in participants if p.get('member_id') == member_id]
            
            privacy_data = {
                'member': member_data,
                'changes': member_changes,
                'fees': member_fees,
                'allocations': member_allocations,
                'open_items': member_open,
                'reminders': member_reminders,
                'events': member_events
            }
            
            privacy_files[f"{member_id}.json"] = json.dumps(privacy_data, indent=' ', ensure_ascii=False)
            
            privacy_log.append({
                'request_id': request_id,
                'date': req_date,
                'member_id': member_id,
                'type': req_type,
                'result': 'done'
            })
    
    return privacy_log, privacy_files, members, updated_audit
