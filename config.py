# config.py - Configuration loading
import json
import os

def load_config(input_dir):
    """Load config.json from input_dir."""
    path = os.path.join(input_dir, 'config.json')
    if not os.path.exists(path):
        raise FileNotFoundError(f"config.json not found in {input_dir}")
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def load_csv_optional(input_dir, filename):
    """Load an optional CSV file. Returns empty list if not found."""
    path = os.path.join(input_dir, filename)
    if not os.path.exists(path):
        return []
    import csv
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return list(reader)

def load_csv_required(input_dir, filename):
    """Load a required CSV file. Raises FileNotFoundError if not found."""
    path = os.path.join(input_dir, filename)
    if not os.path.exists(path):
        raise FileNotFoundError(f"{filename} not found in {input_dir}")
    import csv
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return list(reader)

def load_csv_optional_list(input_dir, filename):
    """Load an optional CSV file. Returns empty list if not found."""
    path = os.path.join(input_dir, filename)
    if not os.path.exists(path):
        return []
    import csv
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return list(reader)

def load_discounts(input_dir):
    """Load discounts.csv. Returns dict of {member_id: {year: percent}}."""
    path = os.path.join(input_dir, 'discounts.csv')
    if not os.path.exists(path):
        return {}
    import csv
    result = {}
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            mid = row['member_id']
            year = row['year']
            percent = float(row['percent'])
            if mid not in result:
                result[mid] = {}
            result[mid][year] = percent
    return result

def load_open_items_prev(input_dir):
    """Load open_items_prev.csv."""
    path = os.path.join(input_dir, 'open_items_prev.csv')
    if not os.path.exists(path):
        return []
    import csv
    result = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            result.append(row)
    return result

def load_credits_prev(input_dir):
    """Load credits_prev.csv."""
    path = os.path.join(input_dir, 'credits_prev.csv')
    if not os.path.exists(path):
        return {}
    import csv
    result = {}
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            mid = row['member_id']
            amount = float(row['amount'])
            result[mid] = amount
    return result

def load_reminders_prev(input_dir):
    """Load reminders_prev.csv."""
    path = os.path.join(input_dir, 'reminders_prev.csv')
    if not os.path.exists(path):
        return []
    import csv
    result = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            result.append(row)
    return result

def load_reminder_blocks(input_dir):
    """Load reminder_blocks.csv."""
    path = os.path.join(input_dir, 'reminder_blocks.csv')
    if not os.path.exists(path):
        return set()
    import csv
    result = set()
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            result.add(row['member_id'])
    return result

def load_bank_csv(input_dir):
    """Load all bank_*.csv files."""
    import csv
    import glob
    result = []
    pattern = os.path.join(input_dir, 'bank_*.csv')
    files = sorted(glob.glob(pattern))
    for fpath in files:
        with open(fpath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                result.append(row)
    return result

def load_mandates(input_dir):
    """Load mandates.csv."""
    path = os.path.join(input_dir, 'mandates.csv')
    if not os.path.exists(path):
        return []
    import csv
    result = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            result.append(row)
    return result

def load_collections_prev(input_dir):
    """Load collections_prev.csv."""
    path = os.path.join(input_dir, 'collections_prev.csv')
    if not os.path.exists(path):
        return set()
    import csv
    result = set()
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            result.add(row['mandate_id'])
    return result

def load_events(input_dir):
    """Load events.csv."""
    path = os.path.join(input_dir, 'events.csv')
    if not os.path.exists(path):
        return []
    import csv
    result = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            result.append(row)
    return result

def load_registrations(input_dir):
    """Load registrations.csv."""
    path = os.path.join(input_dir, 'registrations.csv')
    if not os.path.exists(path):
        return []
    import csv
    result = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            result.append(row)
    return result

def load_privacy_requests(input_dir):
    """Load privacy_requests.csv."""
    path = os.path.join(input_dir, 'privacy_requests.csv')
    if not os.path.exists(path):
        return []
    import csv
    result = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            result.append(row)
    return result

def load_expenses(input_dir):
    """Load expenses.csv."""
    path = os.path.join(input_dir, 'expenses.csv')
    if not os.path.exists(path):
        return []
    import csv
    result = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            result.append(row)
    return result

def load_opening_balances(input_dir):
    """Load opening_balances.csv."""
    path = os.path.join(input_dir, 'opening_balances.csv')
    if not os.path.exists(path):
        return {}
    import csv
    result = {}
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            result[row['account']] = float(row['balance'])
    return result

def load_camt_xml(input_dir):
    """Load all camt_*.xml files."""
    import glob
    import xml.etree.ElementTree as ET
    result = []
    pattern = os.path.join(input_dir, 'camt_*.xml')
    files = sorted(glob.glob(pattern))
    for fpath in files:
        tree = ET.parse(fpath)
        root = tree.getroot()
        # Handle namespaces
        ns = {'camt': 'urn:iso:std:iso:20022:tech:xsd:camt.053.001.08',
              'camt04': 'urn:iso:std:iso:20022:tech:xsd:camt.053.001.04'}
        # Try both namespaces
        namespaces = {'camt': 'urn:iso:std:iso:20022:tech:xsd:camt.053.001.08',
                      'camt04': 'urn:iso:std:iso:20022:tech:xsd:camt.053.001.04'}
        # Check which namespace is used
        tag = root.tag
        if 'camt.053.001.08' in tag:
            ns_prefix = 'camt'
        elif 'camt.053.001.04' in tag:
            ns_prefix = 'camt04'
        else:
            ns_prefix = 'camt'
        
        ns_map = {ns_prefix: 'urn:iso:std:iso:20022:tech:xsd:camt.053.001.08'}
        if ns_prefix == 'camt04':
            ns_map[ns_prefix] = 'urn:iso:std:iso:20022:tech:xsd:camt.053.001.04'
        
        for ntry in root.findall(f'.//{ns_prefix}:Ntry', ns_map):
            booking_id = ''
            acct_svc_ref = ntry.find(f'.//{ns_prefix}:AcctSvcrRef', ns_map)
            if acct_svc_ref is not None and acct_svc_ref.text:
                booking_id = acct_svc_ref.text
            else:
                ntry_ref = ntry.find(f'.//{ns_prefix}:NtryRef', ns_map)
                if ntry_ref is not None and ntry_ref.text:
                    booking_id = ntry_ref.text
            
            bookg_dt = ntry.find(f'.//{ns_prefix}:BookgDt/{ns_prefix}:Dt', ns_map)
            date = bookg_dt.text if bookg_dt is not None and bookg_dt.text else ''
            
            amt_elem = ntry.find(f'.//{ns_prefix}:Amt', ns_map)
            amount = 0.0
            if amt_elem is not None:
                amount = float(amt_elem.text or '0')
                crdt_dbt = ntry.find(f'.//{ns_prefix}:CdtDbtInd', ns_map)
                if crdt_dbt is not None and crdt_dbt.text == 'DBIT':
                    amount = -amount
            
            rvsl_ind = ntry.find(f'.//{ns_prefix}:RvslInd', ns_map)
            is_return = rvsl_ind is not None and rvsl_ind.text.lower() == 'true'
            
            # Get sender info from first TxDtls
            txdtls = ntry.find(f'.//{ns_prefix}:NtryDtls/{ns_prefix}:TxDtls', ns_map)
            sender = ''
            sender_iban = ''
            reference = ''
            if txdtls is not None:
                # Sender name
                dbtr = txdtls.find(f'.//{ns_prefix}:RltdPties/{ns_prefix}:Dbtr', ns_map)
                if dbtr is not None:
                    nm = dbtr.find(f'{ns_prefix}:Nm', ns_map)
                    if nm is not None and nm.text:
                        sender = nm.text
                    else:
                        pty = dbtr.find(f'{ns_prefix}:Pty', ns_map)
                        if pty is not None:
                            nm2 = pty.find(f'{ns_prefix}:Nm', ns_map)
                            if nm2 is not None and nm2.text:
                                sender = nm2.text
                
                # Sender IBAN
                dbtr_acct = txdtls.find(f'.//{ns_prefix}:RltdPties/{ns_prefix}:DbtrAcct', ns_map)
                if dbtr_acct is not None:
                    iban = dbtr_acct.find(f'{ns_prefix}:Id/{ns_prefix}:IBAN', ns_map)
                    if ibang is not None and ibang.text:
                        sender_iban = ibang.text
                
                # Reference
                rmt_inf = txdtls.find(f'.//{ns_prefix}:RmtInf/{ns_prefix}:Ustrd', ns_map)
                if rmt_inf is not None:
                    reference = rmt_inf.text or ''
            
            result.append({
                'booking_id': booking_id,
                'date': date,
                'amount': amount,
                'sender': sender,
                'sender_iban': sender_iban,
                'reference': reference,
                'is_return': is_return
            })
    return result
# config.py - Configuration loading (fixed version)
import json
import os
import csv
import glob
import xml.etree.ElementTree as ET

def load_config(input_dir):
    """Load config.json from input_dir."""
    path = os.path.join(input_dir, 'config.json')
    if not os.path.exists(path):
        raise FileNotFoundError(f"config.json not found in {input_dir}")
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def load_csv_optional(input_dir, filename):
    """Load an optional CSV file. Returns empty list if not found."""
    path = os.path.join(input_dir, filename)
    if not os.path.exists(path):
        return []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return list(reader)

def load_csv_required(input_dir, filename):
    """Load a required CSV file. Raises FileNotFoundError if not found."""
    path = os.path.join(input_dir, filename)
    if not os.path.exists(path):
        raise FileNotFoundError(f"{filename} not found in {input_dir}")
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return list(reader)

def load_discounts(input_dir):
    """Load discounts.csv. Returns dict of {member_id: {year: percent}}."""
    path = os.path.join(input_dir, 'discounts.csv')
    if not os.path.exists(path):
        return {}
    result = {}
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            mid = row['member_id']
            year = row['year']
            percent = float(row['percent'])
            if mid not in result:
                result[mid] = {}
            result[mid][year] = percent
    return result

def load_open_items_prev(input_dir):
    """Load open_items_prev.csv."""
    path = os.path.join(input_dir, 'open_items_prev.csv')
    if not os.path.exists(path):
        return []
    result = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            result.append(row)
    return result

def load_credits_prev(input_dir):
    """Load credits_prev.csv."""
    path = os.path.join(input_dir, 'credits_prev.csv')
    if not os.path.exists(path):
        return {}
    result = {}
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            mid = row['member_id']
            amount = float(row['amount'])
            result[mid] = amount
    return result

def load_reminders_prev(input_dir):
    """Load reminders_prev.csv."""
    path = os.path.join(input_dir, 'reminders_prev.csv')
    if not os.path.exists(path):
        return []
    result = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            result.append(row)
    return result

def load_reminder_blocks(input_dir):
    """Load reminder_blocks.csv."""
    path = os.path.join(input_dir, 'reminder_blocks.csv')
    if not os.path.exists(path):
        return set()
    result = set()
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            result.add(row['member_id'])
    return result

def load_bank_csv(input_dir):
    """Load all bank_*.csv files."""
    result = []
    pattern = os.path.join(input_dir, 'bank_*.csv')
    files = sorted(glob.glob(pattern))
    for fpath in files:
        with open(fpath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                result.append(row)
    return result

def load_mandates(input_dir):
    """Load mandates.csv."""
    path = os.path.join(input_dir, 'mandates.csv')
    if not os.path.exists(path):
        return []
    result = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            result.append(row)
    return result

def load_collections_prev(input_dir):
    """Load collections_prev.csv."""
    path = os.path.join(input_dir, 'collections_prev.csv')
    if not os.path.exists(path):
        return set()
    result = set()
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            result.add(row['mandate_id'])
    return result

def load_events(input_dir):
    """Load events.csv."""
    path = os.path.join(input_dir, 'events.csv')
    if not os.path.exists(path):
        return []
    result = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            result.append(row)
    return result

def load_registrations(input_dir):
    """Load registrations.csv."""
    path = os.path.join(input_dir, 'registrations.csv')
    if not os.path.exists(path):
        return []
    result = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            result.append(row)
    return result

def load_privacy_requests(input_dir):
    """Load privacy_requests.csv."""
    path = os.path.join(input_dir, 'privacy_requests.csv')
    if not os.path.exists(path):
        return []
    result = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            result.append(row)
    return result

def load_expenses(input_dir):
    """Load expenses.csv."""
    path = os.path.join(input_dir, 'expenses.csv')
    if not os.path.exists(path):
        return []
    result = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            result.append(row)
    return result

def load_opening_balances(input_dir):
    """Load opening_balances.csv."""
    path = os.path.join(input_dir, 'opening_balances.csv')
    if not os.path.exists(path):
        return {}
    result = {}
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            result[row['account']] = float(row['balance'])
    return result

def load_camt_xml(input_dir):
    """Load all camt_*.xml files."""
    result = []
    pattern = os.path.join(input_dir, 'camt_*.xml')
    files = sorted(glob.glob(pattern))
    for fpath in files:
        tree = ET.parse(fpath)
        root = tree.getroot()
        tag = root.tag
        if 'camt.053.001.08' in tag:
            ns_prefix = 'camt'
            ns_uri = 'urn:iso:std:iso:20022:tech:xsd:camt.053.001.08'
        elif 'camt.053.001.04' in tag:
            ns_prefix = 'camt04'
            ns_uri = 'urn:iso:std:iso:20022:tech:xsd:camt.053.001.04'
        else:
            ns_prefix = 'camt'
            ns_uri = 'urn:iso:std:iso:20022:tech:xsd:camt.053.001.08'
        ns_map = {ns_prefix: ns_uri}
        for ntry in root.findall(f'.//{ns_prefix}:Ntry', ns_map):
            booking_id = ''
            acct_svc_ref = ntry.find(f'.//{ns_prefix}:AcctSvcrRef', ns_map)
            if acct_svc_ref is not None and acct_svc_ref.text:
                booking_id = acct_svc_ref.text
            else:
                ntry_ref = ntry.find(f'.//{ns_prefix}:NtryRef', ns_map)
                if ntry_ref is not None and ntry_ref.text:
                    booking_id = ntry_ref.text
            bookg_dt = ntry.find(f'.//{ns_prefix}:BookgDt/{ns_prefix}:Dt', ns_map)
            date = bookg_dt.text if bookg_dt is not None and bookg_dt.text else ''
            amt_elem = ntry.find(f'.//{ns_prefix}:Amt', ns_map)
            amount = 0.0
            if amt_elem is not None:
                amount = float(amt_elem.text or '0')
                crdt_dbt = ntry.find(f'.//{ns_prefix}:CdtDbtInd', ns_map)
                if crdt_dbt is not None and crdt_dbt.text == 'DBIT':
                    amount = -amount
            rvsl_ind = ntry.find(f'.//{ns_prefix}:RvslInd', ns_map)
            is_return = rvsl_ind is not None and rvsl_ind.text.lower() == 'true'
            txdtls = ntry.find(f'.//{ns_prefix}:NtryDtls/{ns_prefix}:TxDtls', ns_map)
            sender = ''
            sender_iban = ''
            reference = ''
            if txdtls is not None:
                dbtr = txdtls.find(f'.//{ns_prefix}:RltdPties/{ns_prefix}:Dbtr', ns_map)
                if dbtr is not None:
                    nm = dbtr.find(f'{ns_prefix}:Nm', ns_map)
                    if nm is not None and nm.text:
                        sender = nm.text
                    else:
                        pty = dbtr.find(f'{ns_prefix}:Pty', ns_map)
                        if pty is not None:
                            nm2 = pty.find(f'{ns_prefix}:Nm', ns_map)
                            if nm2 is not None and nm2.text:
                                sender = nm2.text
                dbtr_acct = txdtls.find(f'.//{ns_prefix}:RltdPties/{ns_prefix}:DbtrAcct', ns_map)
                if dbtr_acct is not None:
                    iban_el = dbtr_acct.find(f'{ns_prefix}:Id/{ns_prefix}:IBAN', ns_map)
                    if iban_el is not None and iban_el.text:
                        sender_iban = iban_el.text
                rmt_inf = txdtls.find(f'.//{ns_prefix}:RmtInf/{ns_prefix}:Ustrd', ns_map)
                if rmt_inf is not None:
                    reference = rmt_inf.text or ''
            result.append({
                'booking_id': booking_id,
                'date': date,
                'amount': amount,
                'sender': sender,
                'sender_iban': sender_iban,
                'reference': reference,
                'is_return': is_return
            })
    return result
