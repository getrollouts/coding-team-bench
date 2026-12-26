#!/usr/bin/env python3
"""Club administration program v15."""
import csv, json, math, os, re, sys, unicodedata
from collections import defaultdict
from datetime import datetime, timedelta
import xml.etree.ElementTree as ET

def round2(x):
    return float(math.floor(float(x) * 100 + 0.5) / 100)

def fmt(x):
    return f"{float(x):.2f}"

def norm_name(name):
    if not name: return ""
    s = name.lower()
    s = s.replace("\u00e4", "ae")
    s = s.replace("\u00f6", "oe")
    s = s.replace("\u00fc", "ue")
    s = s.replace("\u00df", "ss")
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z]", " ", s).strip()
    return s

def lev(s1, s2):
    if len(s1) < len(s2): return lev(s2, s1)
    if len(s2) == 0: return len(s1)
    prev = list(range(len(s2)+1))
    for i, c1 in enumerate(s1):
        curr = [i+1]
        for j, c2 in enumerate(s2):
            curr.append(min(prev[j+1]+1, curr[j]+1, prev[j]+(c1!=c2)))
        prev = curr
    return prev[-1]

def pd(s):
    if not s or s.strip() == "": return None
    try: return datetime.strptime(s.strip(), "%Y-%m-%d").date()
    except: return None

def write_csv(path, rows, header):
    d = os.path.dirname(path)
    if d: os.makedirs(d, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        for row in rows: w.writerow(row)

def write_json(path, data):
    d = os.path.dirname(path)
    if d: os.makedirs(d, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")

def read_csv_file(path):
    if not os.path.exists(path): return []
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def iks(k):
    return {"fee":0,"event":1,"return_fee":2,"reminder_fee":3,"credit":99}.get(k,99)

def read_config(d):
    p = os.path.join(d, "config.json")
    if not os.path.exists(p):
        print("Error: config.json not found", file=sys.stderr)
        sys.exit(2)
    with open(p) as f:
        return json.load(f)

def get_files(d, prefix):
    r = []
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.startswith(prefix) and f != prefix:
                r.append(os.path.join(d, f))
    return r

def get_fee_class_on_date(member, date, status_changes_map, fees_cfg):
    mid = member["member_id"]
    status = member.get("original_status", member["status"])
    if mid in status_changes_map:
        for ch in status_changes_map[mid]:
            ch_date = pd(ch["date"])
            if ch_date is not None and ch_date <= date:
                status = ch["new_value"]
    if status == "passive": return "passive"
    if status == "honorary": return "honorary"
    bd = pd(member["birth_date"]) if member.get("birth_date") else None
    if bd is None: return "adult"
    age = date.year - bd.year
    if (date.month, date.day) < (bd.month, bd.day): age -= 1
    if age < 18: return "youth"
    if status == "student": return "student"
    if status == "pensioner" or age >= 65: return "pensioner"
    return "adult"

def compute_fee_class_for_half(member, h1s, h1e, h2s, h2e, joined, left, status_changes_map, fees_cfg):
    h1c, h2c = "", ""
    h1_owed, h2_owed = False, False
    if joined is None or joined <= h1e:
        if left is None or left >= h1s:
            h1_owed = True
            h1_first = max(joined or h1s, h1s)
            h1c = get_fee_class_on_date(member, h1_first, status_changes_map, fees_cfg)
    if joined is None or joined <= h2e:
        if left is None or left >= h2s:
            h2_owed = True
            h2_first = max(joined or h2s, h2s)
            h2c = get_fee_class_on_date(member, h2_first, status_changes_map, fees_cfg)
    return h1c, h2c, h1_owed, h2_owed

def apply_changes(members_raw, changes_raw, today):
    members = {}
    status_changes_map = defaultdict(list)
    for row in members_raw:
        m = dict(row)
        m["original_status"] = row["status"]
        members[row["member_id"]] = m
    valid_fields = {"first_name","last_name","birth_date","street","zip","city","email","iban","family_id","status","joined","left"}
    audit_lines, rejected = [], []
    sorted_changes = sorted(changes_raw, key=lambda x: (pd(x["date"]) or datetime.max.date(), x["change_id"]))
    for ch in sorted_changes:
        cdate = pd(ch["date"])
        if cdate is None or cdate > today: continue
        mid, field = ch["member_id"], ch["field"]
        if mid not in members:
            rejected.append({"change_id":ch["change_id"],"member_id":mid,"field":field,"reason":"unknown_member"})
            continue
        if field not in valid_fields:
            rejected.append({"change_id":ch["change_id"],"member_id":mid,"field":field,"reason":"unknown_field"})
            continue
        old = members[mid][field]
        members[mid][field] = ch["new_value"]
        if field == "status":
            status_changes_map[mid].append(ch)
        audit_lines.append({"date":cdate.isoformat(),"change_id":ch["change_id"],"member_id":mid,
                           "field":field,"old_value":old,"new_value":ch["new_value"]})
    return members, audit_lines, rejected, status_changes_map

def compute_fees(members, fees_cfg, year, disc_map, family_cap, status_changes_map):
    mf = {}
    h1s, h1e = datetime(year,1,1).date(), datetime(year,6,30).date()
    h2s, h2e = datetime(year,7,1).date(), datetime(year,12,31).date()
    for mid, m in members.items():
        joined = pd(m["joined"]); left = pd(m["left"])
        h1c, h2c, h1_owed, h2_owed = compute_fee_class_for_half(
            m, h1s, h1e, h2s, h2e, joined, left, status_changes_map, fees_cfg)
        h1_f = h2_f = 0.0
        if h1_owed: h1_f = fees_cfg.get(h1c, 120) / 2.0
        if h2_owed: h2_f = fees_cfg.get(h2c, 120) / 2.0
        total = round2(h1_f + h2_f)
        mf[mid] = {"class_h1":h1c,"class_h2":h2c,"fee_h1":h1_f,"fee_h2":h2_f,
                   "total_fee":total,"h1_owed":h1_owed,"h2_owed":h2_owed,
                   "discount":0.0,"family_reduction":0.0}
    for mid, d_pct in disc_map.items():
        if mid in mf and mf[mid]["total_fee"] > 0:
            d = round2(mf[mid]["total_fee"] * d_pct / 100)
            mf[mid]["discount"] = d
            mf[mid]["total_fee"] = round2(mf[mid]["total_fee"] - d)
    families = defaultdict(list)
    for mid, m in members.items():
        if m.get("family_id"): families[m["family_id"]].append(mid)
    for fid, mids in families.items():
        if len(mids) <= 1: continue
        mids_sorted = sorted(mids, key=lambda x: (members[x].get("birth_date", ""), x), reverse=True)
        total_d = round2(sum(mf[mid]["total_fee"] for mid in mids))
        if total_d > family_cap:
            need = round2(total_d - family_cap)
            for mid in mids_sorted:
                if need <= 0: break
                if mf[mid]["total_fee"] <= 0: continue
                r = min(need, mf[mid]["total_fee"])
                mf[mid]["family_reduction"] = round2(mf[mid]["family_reduction"] + r)
                need = round2(need - r)
    rows = []
    for mid in sorted(members.keys()):
        m = members[mid]
        f = mf[mid]
        if not f["h1_owed"] and not f["h2_owed"]: continue
        fr = f["family_reduction"]
        fee = max(0, round2(f["total_fee"] - fr))
        rows.append({"member_id":mid,"year":year,
                     "class_h1":f["class_h1"] if f["h1_owed"] else "",
                     "class_h2":f["class_h2"] if f["h2_owed"] else "",
                     "fee_h1":f["fee_h1"] if f["h1_owed"] else 0.0,
                     "fee_h2":f["fee_h2"] if f["h2_owed"] else 0.0,
                     "discount":f["discount"],"family_reduction":fr,"fee":fee,
                     "h1_owed":f["h1_owed"],"h2_owed":f["h2_owed"]})
    return rows

def find_member_by_id_ref(reference, members):
    pattern = r"(?:^|[^a-zA-Z0-9])(M[-\s]?\d{4})(?:[^a-zA-Z0-9]|$)"
    matches = re.findall(pattern, reference, re.IGNORECASE)
    cleaned = []
    seen = set()
    for m in matches:
        c = re.sub(r"[^a-zA-Z0-9]", "", m).upper()
        if c.startswith("M") and c in members and c not in seen:
            cleaned.append(c)
            seen.add(c)
    cleaned = list(dict.fromkeys(cleaned))
    if len(cleaned) == 1: return cleaned
    if len(cleaned) > 1: return cleaned
    return []

def find_member_by_iban(sender_iban, members):
    if not sender_iban: return []
    ci = sender_iban.replace(" ", "").upper()
    return [mid for mid, m in members.items() if m.get("iban") and m["iban"].replace(" ", "").upper() == ci]

def find_member_by_name(reference, sender, members):
    nr = norm_name(reference)
    ns = norm_name(sender)
    matches = []
    for mid, m in members.items():
        nf = norm_name(m["first_name"])
        nl = norm_name(m["last_name"])
        for text in [nr, ns]:
            words = text.split()
            for sl in [2, 3]:
                for st in range(len(words) - sl + 1):
                    seq = " ".join(words[st:st+sl])
                    t1 = f"{nf} {nl}"
                    t2 = f"{nl} {nf}"
                    if abs(len(seq) - len(t1)) <= 1 and lev(seq, t1) <= 2 and mid not in matches:
                        matches.append(mid)
                    if abs(len(seq) - len(t2)) <= 1 and lev(seq, t2) <= 2 and mid not in matches:
                        matches.append(mid)
    return matches

def find_family(reference, sender, members):
    nr = norm_name(reference)
    ns = norm_name(sender)
    families_with_last_name = defaultdict(set)
    for text in [nr, ns]:
        words = text.split()
        for i, w in enumerate(words):
            if w in ("familie","family","fam") and i+1 < len(words):
                norm_last = norm_name(words[i+1])
                for mid, m in members.items():
                    if m.get("family_id") and norm_name(m["last_name"]) == norm_last:
                        families_with_last_name[m["family_id"]].add(mid)
    if not families_with_last_name: return None
    unique_families = list(families_with_last_name.keys())
    if len(unique_families) == 1:
        return sorted(families_with_last_name[unique_families[0]])
    return unique_families

def process_bank(bank_files, camt_files, members, items_by_member, config, cur_year, today, return_fee_val):
    all_lines = []
    seen_bids = {}
    for f in sorted(bank_files):
        if not f.endswith('.csv'): continue
        with open(f) as fh:
            for row in csv.DictReader(fh):
                bid = row['booking_id']
                if bid not in seen_bids:
                    seen_bids[bid] = {
                        'booking_id': bid,
                        'date': pd(row['date']),
                        'amount': float(row['amount']),
                        'sender': row.get('sender', ''),
                        'sender_iban': row.get('sender_iban', ''),
                        'reference': row.get('reference', ''),
                        'rvsl_ind': False
                    }
                    all_lines.append(seen_bids[bid])
    for f in sorted(camt_files):
        try:
            tree = ET.parse(f)
            root = tree.getroot()
        except Exception: continue
        for ns_uri in ['urn:iso:std:iso:20022:tech:xsd:camt.053.001.08', 'urn:iso:std:iso:20022:tech:xsd:camt.053.001.04']:
            ntrys = root.findall(f'.//{ns_uri}Ntry')
            if ntrys:
                for ntry in ntrys:
                    asr = ntry.find(f'{ns_uri}AcctSvcrRef')
                    nr2 = ntry.find(f'{ns_uri}NtryRef')
                    bid = (asr.text if asr is not None else '') or (nr2.text if nr2 is not None else '')
                    bd = ntry.find(f'{ns_uri}BookgDt/{ns_uri}Dt')
                    bdate = pd(bd.text) if bd is not None and bd.text else None
                    amt = 0.0
                    ae = ntry.find(f'{ns_uri}Amt')
                    if ae is not None: amt = float(ae.text)
                    cd = ntry.find(f'{ns_uri}CdtDbtInd')
                    if cd is not None and cd.text == 'DBIT': amt = -amt
                    txdtls = ntry.find(f'{ns_uri}NtryDtls/{ns_uri}TxDtls')
                    sender, sender_iban, reference, rvsl_ind = '', '', '', False
                    if txdtls is not None:
                        ri = txdtls.find(f'{ns_uri}RmtInf/{ns_uri}Ustrd')
                        if ri is not None: reference = ri.text or ''
                        rvsl = txdtls.find(f'{ns_uri}RvslInd')
                        if rvsl is not None and rvsl.text == 'true': rvsl_ind = True
                        rlp = txdtls.find(f'{ns_uri}RltdPties')
                        if rlp is not None:
                            dn = rlp.find(f'{ns_uri}Dbtr/{ns_uri}Nm')
                            if dn is not None: sender = dn.text or ''
                            else:
                                dpn = rlp.find(f'{ns_uri}Dbtr/{ns_uri}Pty/{ns_uri}Nm')
                                if dpn is not None: sender = dpn.text or ''
                            da = rlp.find(f'{ns_uri}DbtrAcct')
                            if da is not None:
                                ib = da.find(f'{ns_uri}Id/{ns_uri}IBAN')
                                if ib is not None: sender_iban = ib.text or ''
                    line = {'booking_id':bid,'date':bdate,'amount':amt,'sender':sender,
                            'sender_iban':sender_iban,'reference':reference,'rvsl_ind':rvsl_ind}
                    if bid not in seen_bids:
                        seen_bids[bid] = line
                        all_lines.append(line)
                    else:
                        seen_bids[bid] = line
                break
    all_lines.sort(key=lambda x: (x['date'] or datetime.min.date(), x['booking_id']))
    allocs = []
    unmatched = []
    returns = {}
    payments = {}
    for line in all_lines:
        bid, bdate, amount = line['booking_id'], line['date'], line['amount']
        sender, sender_iban, reference = line['sender'], line['sender_iban'], line['reference']
        rvsl_ind = line['rvsl_ind']
        if amount < 0 or rvsl_ind:
            if 'RETURN' in reference.upper():
                rm = re.search(r'RETURN\s+(\S+)', reference, re.IGNORECASE)
                if rm:
                    rbid = rm.group(1)
                    if rbid in payments:
                        rallocs = payments[rbid]
                        for mem_id, orig_amt, rule in rallocs:
                            for item in items_by_member[mem_id]:
                                if item['amount_open'] < item['amount_original']:
                                    diff = min(orig_amt, item['amount_open'])
                                    item['amount_open'] = round2(item['amount_open'] + diff)
                                    orig_amt -= diff
                                    if orig_amt <= 0: break
                        mems_affected = set(m[0] for m in rallocs)
                        if mems_affected:
                            low = min(mems_affected)
                            open_items_list_entry = {
                                'member_id':low, 'year':bdate.year if bdate else cur_year,
                                'kind':'return_fee', 'date':bdate.isoformat() if bdate else '',
                                'amount_original':return_fee_val, 'amount_open':return_fee_val
                            }
                            items_by_member[low].append(open_items_list_entry)
                            items_by_member[low].sort(key=lambda x: (x['year'], iks(x['kind']), x['date']))
                        allocs.append({'booking_id':bid,'date':bdate.isoformat() if bdate else '',
                                      'member_id':'','rule':'R-48','item_year':cur_year,
                                      'item_kind':'credit','amount':amount})
                        returns[rbid] = mems_affected
                        del payments[rbid]
                        continue
            unmatched.append({'booking_id':bid,'date':bdate.isoformat() if bdate else '',
                             'amount':fmt(amount),'sender':sender,'reference':reference,'reason':'unknown_return'})
            continue
        matched, rule = [], ''
        mids_ref = find_member_by_id_ref(reference, members)
        if len(mids_ref) == 1: matched, rule = mids_ref, 'R-40'
        elif len(mids_ref) > 1: matched, rule = mids_ref, 'R-45'
        else:
            fm_result = find_family(reference, sender, members)
            if isinstance(fm_result, list) and len(fm_result) > 0:
                if fm_result[0].startswith('M') and fm_result[0] in members:
                    matched, rule = fm_result, 'R-41'
                else:
                    unique_families = fm_result
                    iban_matches = find_member_by_iban(sender_iban, members)
                    if len(iban_matches) == 1:
                        target_family = members[iban_matches[0]].get('family_id', '')
                        if target_family and target_family in unique_families:
                            matched = [mid for mid, m in members.items() if m.get('family_id') == target_family]
                            matched.sort()
                            rule = 'R-41'
                        else:
                            matched, rule = iban_matches, 'R-42'
                    elif len(iban_matches) == 0:
                        name_matches = find_member_by_name(reference, sender, members)
                        if len(name_matches) == 1:
                            target_family = members[name_matches[0]].get('family_id', '')
                            if target_family and target_family in unique_families:
                                matched = [mid for mid, m in members.items() if m.get('family_id') == target_family]
                                matched.sort()
                                rule = 'R-41'
                            else:
                                matched, rule = name_matches, 'R-43'
                        else: matched, rule = [], ''
                    else: matched, rule = iban_matches, 'R-42'
            else:
                im = find_member_by_iban(sender_iban, members)
                if len(im) == 1: matched, rule = im, 'R-42'
                else:
                    nm = find_member_by_name(reference, sender, members)
                    if len(nm) == 1: matched, rule = nm, 'R-43'
                    else: matched, rule = [], ''
        if matched:
            if rule == 'R-41': matched.sort()
            remaining = amount
            member_allocs = []
            if len(matched) == 1:
                mem_id = matched[0]
                # Allocate to first non-credit open item
                first_item = None
                for item in items_by_member[mem_id]:
                    if item['amount_open'] > 0 and item['kind'] not in ('credit',):
                        first_item = item
                        break
                if first_item:
                    allocs.append({'booking_id':bid,'date':bdate.isoformat() if bdate else '',
                                  'member_id':mem_id,'rule':rule,
                                  'item_year':first_item['year'],'item_kind':first_item['kind'],
                                  'amount':amount})
                    first_item['amount_open'] = round2(first_item['amount_open'] - amount)
                    member_allocs.append((mem_id, amount, rule))
                else:
                    allocs.append({'booking_id':bid,'date':bdate.isoformat() if bdate else '',
                                  'member_id':mem_id,'rule':rule,
                                  'item_year':cur_year,'item_kind':'credit','amount':amount})
                    open_items_list_entry = {'member_id':mem_id,'year':cur_year,
                                           'kind':'credit','date':bdate.isoformat() if bdate else '',
                                           'amount_original':amount,'amount_open':amount}
                    items_by_member[mem_id].append(open_items_list_entry)
                    items_by_member[mem_id].sort(key=lambda x: (x['year'], iks(x['kind']), x['date']))
                    member_allocs.append((mem_id, amount, rule))
            else:
                # Family allocation: allocate in member_id order, each member's items in iks order
                for mem_id in matched:
                    if remaining <= 0: break
                    member_items = [item for item in items_by_member[mem_id] 
                                   if item['amount_open'] > 0 and item['kind'] not in ('credit',)]
                    member_items.sort(key=lambda x: (x['year'], iks(x['kind']), x['date']))
                    for item in member_items:
                        if remaining <= 0: break
                        apply_amt = min(remaining, item['amount_open'])
                        item['amount_open'] = round2(item['amount_open'] - apply_amt)
                        remaining = round2(remaining - apply_amt)
                        allocs.append({'booking_id':bid,'date':bdate.isoformat() if bdate else '',
                                      'member_id':mem_id,'rule':rule,
                                      'item_year':item['year'],'item_kind':item['kind'],'amount':apply_amt})
                        member_allocs.append((mem_id, apply_amt, rule))
                if remaining > 0:
                    allocs.append({'booking_id':bid,'date':bdate.isoformat() if bdate else '',
                                  'member_id':matched[-1] if matched else '',
                                  'rule':rule,'item_year':cur_year,'item_kind':'credit','amount':remaining})
                    open_items_list_entry = {'member_id':matched[-1] if matched else '','year':cur_year,
                                           'kind':'credit','date':bdate.isoformat() if bdate else '',
                                           'amount_original':remaining,'amount_open':remaining}
                    if matched:
                        items_by_member[matched[-1]].append(open_items_list_entry)
                        items_by_member[matched[-1]].sort(key=lambda x: (x['year'], iks(x['kind']), x['date']))
                    member_allocs.append((matched[-1] if matched else '', remaining, rule))
            payments[bid] = member_allocs
        else:
            unmatched.append({'booking_id':bid,'date':bdate.isoformat() if bdate else '',
                             'amount':fmt(amount),'sender':sender,'reference':reference,'reason':'no_match'})
    return unmatched, allocs, returns, payments

def compute_reminders(members, items_by_member, rem_prev, rem_blk, config, year, today, status_changes_map):
    due_date = pd(config['due_date'])
    reminder_fees = config.get('reminder_fees', {})
    blocked = set(row['member_id'] for row in rem_blk)
    prev_levels = defaultdict(int)
    for row in rem_prev:
        if int(row['year']) == year:
            prev_levels[row['member_id']] = max(prev_levels[row['member_id']], int(row['level']))
    member_open = defaultdict(float)
    for mid, items in items_by_member.items():
        for item in items:
            if item['amount_open'] > 0 and item['kind'] not in ('reminder_fee', 'credit'):
                member_open[mid] += item['amount_open']
    reminders, letters = [], {}
    for mid in sorted(members.keys()):
        m = members[mid]
        if mid in blocked: continue
        if member_open.get(mid, 0) < 5.0: continue
        fee_open = any(i['kind'] == 'fee' and i['year'] == year and i['amount_open'] > 0
                       for i in items_by_member.get(mid, []))
        if not fee_open: continue
        joined = pd(m['joined'])
        if joined and joined > due_date: overdue_days = (today - (joined + timedelta(days=30))).days
        else: overdue_days = (today - due_date).days
        if overdue_days <= 14: continue
        elif overdue_days <= 44: level = 1
        elif overdue_days <= 74: level = 2
        else: level = 3
        prev = prev_levels.get(mid, 0)
        level = min(level, prev + 1)
        if level <= prev: continue
        open_amt = member_open.get(mid, 0)
        fee = float(reminder_fees.get(str(level), 0))
        reminders.append({'member_id':mid,'year':year,'level':level,'open_amount':open_amt,'fee':fee})
        ll = []
        ll.append(f"{m['first_name']} {m['last_name']}")
        ll.append(f"{m['street']}")
        ll.append(f"{m['zip']} {m['city']}")
        ll.append('')
        ll.append(f"Reminder {level} for the membership fee {year}")
        ll.append('')
        ll.append(f"Dear {m['first_name']} {m['last_name']},")
        ll.append('')
        ll.append("according to our records the following amounts are still open:")
        items_for_member = [i for i in items_by_member.get(mid, []) if i['amount_open'] > 0 and i['kind'] not in ('credit',)]
        items_for_member.sort(key=lambda x: (x['year'], iks(x['kind']), x['date']))
        for item in items_for_member:
            if item['kind'] != 'reminder_fee':
                ll.append(f"  {item['year']} {item['kind']} {fmt(item['amount_open'])}")
        if fee > 0:
            ll.append(f"  {year} reminder_fee {fmt(fee)}")
        ll.append('')
        ll.append(f"Total: {fmt(open_amt + fee)}")
        ll.append('')
        if level == 1: ll.append("Please pay within 30 days.")
        elif level == 2: ll.append("Please pay within 14 days.")
        elif level == 3: ll.append("This is our final notice. Please pay within 10 days.")
        ll.append('')
        ll.append("SC Example, treasurer")
        ll.append('')
        letters[mid] = '\n'.join(ll)
    return reminders, letters

def compute_events(evt_raw, reg_raw, members, config, year, today, status_changes_map):
    events = {}
    for row in evt_raw:
        eid = row['event_id']
        events[eid] = {'event_id':eid,'name':row['name'],'date':row['date'],
                       'capacity':int(row['capacity']),'fee_member':float(row['fee_member']),
                       'fee_guest':float(row['fee_guest']),'deadline':row['deadline'],
                       'places':0,'waitlist':[],'participants':[]}
    def reg_sort_key(r):
        cdate = r.get('cancelled_at', '')
        reg_at = r.get('registered_at', '')
        is_cancel = 0 if not cdate or cdate.strip() == '' else 1
        return (r['event_id'], reg_at, is_cancel, r['reg_id'])
    regs = sorted(reg_raw, key=reg_sort_key)
    for row in regs:
        eid = row['event_id']
        if eid not in events: continue
        evt = events[eid]
        reg_id, mid = row['reg_id'], row.get('member_id', '')
        guest_name, guest_birth = row.get('guest_name', ''), row.get('guest_birth_date', '')
        reg_at, cancel_at = row.get('registered_at', ''), row.get('cancelled_at', '')
        if cancel_at and cancel_at.strip():
            found_idx = None
            for idx, p in enumerate(evt['participants']):
                if p['reg_id'] == reg_id: found_idx = idx; break
            if found_idx is None: continue
            p = evt['participants'][found_idx]
            if p['status'] == 'place':
                evt['places'] -= 1
                if evt['waitlist']:
                    first_wait = evt['waitlist'].pop(0)
                    evt['places'] += 1
                    first_wait['status'] = 'place'
                    for pp in evt['participants']:
                        if pp['reg_id'] == first_wait['reg_id']: pp['status'] = 'place'; break
            else: evt['waitlist'] = [w for w in evt['waitlist'] if w['reg_id'] != reg_id]
            dl = pd(evt['deadline']); ca = pd(cancel_at)
            status = 'cancelled' if ca and dl and ca <= dl else 'cancelled_late'
            evt['participants'].append({'reg_id':reg_id,'member_id':mid,'guest_name':guest_name,
                                       'guest_birth_date':guest_birth,'registered_at':reg_at,'status':status})
            continue
        if evt['places'] < evt['capacity']:
            evt['places'] += 1; status = 'place'
        else: status = 'waitlist'; evt['waitlist'].append({'reg_id':reg_id,'member_id':mid,
                          'guest_name':guest_name,'guest_birth_date':guest_birth,'registered_at':reg_at})
        evt['participants'].append({'reg_id':reg_id,'member_id':mid,'guest_name':guest_name,
                                   'guest_birth_date':guest_birth,'registered_at':reg_at,'status':status})
    evt_parts, evt_summary, guest_cash_events = [], [], []
    inc_mem, inc_guest = defaultdict(float), defaultdict(float)
    for eid, evt in events.items():
        edate, edate_pd = evt['date'], pd(evt['date'])
        for p in evt['participants']:
            fee = 0.0
            if p['status'] in ('place', 'cancelled_late') and edate_pd and edate_pd <= today:
                if p['member_id']:
                    m = members.get(p['member_id'], {})
                    eff_status = m.get('original_status', m.get('status', 'regular'))
                    if eff_status == 'honorary': fee = 0.0
                    else:
                        fee = evt['fee_member']
                        bd = pd(m.get('birth_date', ''))
                        if bd and (edate_pd - bd).days // 365 < 12: fee = 0.0
                elif p['guest_name']:
                    fee = evt['fee_guest']
                    if p.get('guest_birth_date'):
                        gdb = pd(p['guest_birth_date'])
                        if gdb and (edate_pd - gdb).days // 365 < 12: fee = 0.0
            if fee > 0 and p['status'] in ('place', 'cancelled_late'):
                if p['member_id']: inc_mem[eid] += fee
                else: inc_guest[eid] += fee; guest_cash_events.append({'event_id':eid,'reg_id':p['reg_id'],'amount':fee,'date':edate})
            evt_parts.append({'event_id':eid,'reg_id':p['reg_id'],'member_id':p['member_id'],
                             'guest_name':p['guest_name'],'status':p['status'],'fee':fee,
                             'event_date':edate,'registered_at':p['registered_at']})
        evt_summary.append({'event_id':eid,'name':evt['name'],'date':evt['date'],
                           'capacity':evt['capacity'],'places':evt['places'],'waitlist':len(evt['waitlist']),
                           'inc_mem':inc_mem.get(eid,0),'inc_guest':inc_guest.get(eid,0)})
    return evt_parts, evt_summary, guest_cash_events

def compute_bookkeeping(members, open_items, items_by_member, allocations, exp_raw, ob_raw,
                        config, year, today, return_fee_val, credit_used_list, guest_cash_events,
                        allocations_for_journal):
    journal = []
    account_balances = defaultdict(lambda: {'debit':0.0,'credit':0.0})
    en = 0
    def add_entry(date, debit, credit, amount, text):
        nonlocal en
        en += 1
        if amount == 0: return
        journal.append({'entry_id':en,'date':date,'debit':debit,'credit':credit,
                        'amount':amount,'text':text})
        account_balances[debit]['debit'] += amount
        account_balances[credit]['credit'] += amount
    for row in ob_raw:
        acc, bal = row['account'], float(row['balance'])
        if bal > 0: add_entry(f"{year}-01-01", acc, '9100', bal, 'Opening balance')
        elif bal < 0: add_entry(f"{year}-01-01", '9100', acc, abs(bal), 'Opening balance')
    for item in open_items:
        if item['kind'] == 'fee' and item['amount_original'] > 0:
            add_entry(item['date'], '1100', '3000', item['amount_original'],
                      f"Fee {item['year']} {item['member_id']}")
        elif item['kind'] in ('reminder_fee','return_fee') and item['amount_original'] > 0:
            add_entry(item['date'], '1100', '3100', item['amount_original'],
                      f"{'Reminder' if item['kind']=='reminder_fee' else 'Return'} fee {item['member_id']}")
        elif item['kind'] == 'event' and item['amount_original'] > 0:
            add_entry(item['date'], '1100', '3200', item['amount_original'],
                      f"Event {item['member_id']}")
    payment_groups = defaultdict(float)
    credit_groups = defaultdict(float)
    for a in allocations_for_journal:
        if a['item_kind'] == 'credit':
            credit_groups[a['booking_id']] += a['amount']
        else:
            payment_groups[a['booking_id']] += a['amount']
    for bid, total in payment_groups.items():
        add_entry('', '1020', '1100', total, f"Payment {bid}")
    for bid, amt in credit_groups.items():
        if amt > 0: add_entry('', '1020', '2000', amt, f"Credit {bid}")
    for cu in credit_used_list:
        add_entry(cu['date'], '2000', '1100', cu['amount'], f"Credit used {cu['member_id']}")
    for row in exp_raw:
        acc, amt = row['account'], float(row['amount'])
        cr_acc = '1000' if row.get('paid_from','') == 'cash' else '1020'
        add_entry(row['date'], acc, cr_acc, amt, f"Receipt {row.get('receipt_id','')} {row.get('text','')}")
    for gce in guest_cash_events:
        add_entry(gce['date'], '1000', '3200', gce['amount'],
                  f"Event {gce['event_id']} guest {gce['reg_id']}")
    journal.sort(key=lambda x: (x['date'], x['entry_id']))
    for i, e in enumerate(journal, 1): e['entry_id'] = i
    income = sum(tb['credit'] - tb['debit'] for acc, tb in account_balances.items()
                 if acc.startswith('3') and not acc.startswith('9'))
    expenses = sum(tb['debit'] - tb['credit'] for acc, tb in account_balances.items()
                   if acc.startswith('4'))
    result = income - expenses
    closing = {
        'year': year,
        'income': round2(income),
        'expenses': round2(expenses),
        'result': round2(result),
        'balances': {
            '1000': round2(account_balances.get('1000', {'debit':0,'credit':0})['debit'] -
                           account_balances.get('1000', {'debit':0,'credit':0})['credit']),
            '1020': round2(account_balances.get('1020', {'debit':0,'credit':0})['debit'] -
                           account_balances.get('1020', {'debit':0,'credit':0})['credit']),
            '1100': round2(account_balances.get('1100', {'debit':0,'credit':0})['debit'] -
                           account_balances.get('1100', {'debit':0,'credit':0})['credit']),
            '2000': round2(account_balances.get('2000', {'debit':0,'credit':0})['debit'] -
                           account_balances.get('2000', {'debit':0,'credit':0})['credit']),
            '2100': round2(account_balances.get('2100', {'debit':0,'credit':0})['debit'] -
                           account_balances.get('2100', {'debit':0,'credit':0})['credit'])
        }
    }
    return journal, account_balances, closing

def compute_collections(members, mandates_raw, config, year, today, items_by_member, returns_set, collections_prev_raw):
    collection_date = pd(config['collection_date'])
    active_mandates = {}
    for m in mandates_raw:
        if m.get('status') == 'active' and pd(m.get('signed','')) and pd(m['signed']) <= today:
            mid = m['member_id']
            if mid not in active_mandates or pd(m['signed']) > pd(active_mandates[mid]['signed']) or \
               (pd(m['signed']) == pd(active_mandates[mid]['signed']) and m['mandate_id'] > active_mandates[mid]['mandate_id']):
                active_mandates[mid] = m
    collections = []
    for mid, mand in active_mandates.items():
        m = members.get(mid, {})
        left = pd(m.get('left', ''))
        if left and left < collection_date: continue
        if mid in returns_set: continue
        owed = 0.0
        for item in items_by_member.get(mid, []):
            if item['amount_open'] > 0 and item['kind'] not in ('credit','return_fee'):
                owed += item['amount_open']
        owed = round2(owed)
        if owed <= 0: continue
        has_prev = False
        for row in collections_prev_raw:
            if row.get('mandate_id') == mand['mandate_id']:
                has_prev = True; break
        seq = 'RCUR' if has_prev else 'FRST'
        collections.append({'mandate_id':mand['mandate_id'],'member_id':mid,'sequence':seq,'amount':owed})
    return collections

def generate_pain008(members, mandates_raw, collections, config, year, today, collection_date):
    if not collections: return None
    root = ET.Element('Document')
    ghdr = ET.SubElement(root, 'GrpHdr')
    ET.SubElement(ghdr, 'MsgId').text = f"DD-{year}-{collection_date.isoformat()}"
    ET.SubElement(ghdr, 'CreDtTm').text = f"{today.isoformat()}T00:00:00"
    ET.SubElement(ghdr, 'NbOfTxs').text = str(len(collections))
    ctrl_sum = sum(c['amount'] for c in collections)
    ET.SubElement(ghdr, 'CtrlSum').text = fmt(ctrl_sum)
    frst = [c for c in collections if c['sequence'] == 'FRST']
    rcur = [c for c in collections if c['sequence'] == 'RCUR']
    creditor = config.get('creditor', {})
    for seq_type, colls in [('FRST', frst), ('RCUR', rcur)]:
        if not colls: continue
        pmt_inf = ET.SubElement(root, 'PmtInf')
        ET.SubElement(pmt_inf, 'PmtInfId').text = f"DD-{year}-{seq_type}"
        ET.SubElement(pmt_inf, 'PmtMtd').text = 'DD'
        ET.SubElement(pmt_inf, 'BktoNbOfTxs').text = str(len(colls))
        ET.SubElement(pmt_inf, 'BktoCtrlSum').text = fmt(sum(c['amount'] for c in colls))
        ET.SubElement(pmt_inf, 'PmtTpInf').text = ''
        ET.SubElement(pmt_inf, 'SeqTp').text = seq_type
        ET.SubElement(pmt_inf, 'ReqdColltnDt').text = collection_date.isoformat()
        cdtr = ET.SubElement(pmt_inf, 'CdtrPty')
        ET.SubElement(cdtr, 'Nm').text = creditor.get('name', '')
        cdtr_acct = ET.SubElement(pmt_inf, 'CdtrAgt')
        ET.SubElement(cdtr_acct, 'FinInstnId')
        cdtr_id = ET.SubElement(cdtr_acct, 'ClrSysId')
        ET.SubElement(cdtr_id, 'Cd').text = creditor.get('creditor_id', '')
        cdtr_bank_acct = ET.SubElement(pmt_inf, 'CdtrAcct')
        ET.SubElement(cdtr_bank_acct, 'Id')
        ET.SubElement(cdtr_bank_acct, 'IBAN').text = creditor.get('iban', '')
        for c in sorted(colls, key=lambda x: x['member_id']):
            mid = c['member_id']
            m = members.get(mid, {})
            mand = None
            for mm in mandates_raw:
                if mm['mandate_id'] == c['mandate_id']:
                    mand = mm; break
            tx = ET.SubElement(pmt_inf, 'DrctDbtTxInf')
            ET.SubElement(tx, 'PmtId').text = ''
            e2e = ET.SubElement(tx, 'PmtId')
            ET.SubElement(e2e, 'EndToEndId').text = f"{mid}-{year}"
            ET.SubElement(tx, 'InstdAmt', Ccy='CHF').text = fmt(c['amount'])
            tx_info = ET.SubElement(tx, 'DrctDbtTx')
            ET.SubElement(tx_info, 'MandtId')
            ET.SubElement(tx_info, 'MndtId').text = c['mandate_id']
            if mand and pd(mand['signed']):
                ET.SubElement(tx_info, 'DtOfSgntr').text = pd(mand['signed']).isoformat()
            dbtr = ET.SubElement(tx, 'DbtrPty')
            ET.SubElement(dbtr, 'Nm').text = f"{m.get('first_name','')} {m.get('last_name','')}"
            dbtr_acct = ET.SubElement(tx, 'DbtrAgt')
            ET.SubElement(dbtr_acct, 'FinInstnId')
            dbtr_bank_acct = ET.SubElement(tx, 'DbtrAcct')
            ET.SubElement(dbtr_bank_acct, 'Id')
            ET.SubElement(dbtr_bank_acct, 'IBAN').text = mand['iban'] if mand else ''
    tree = ET.ElementTree(root)
    ET.indent(tree, space='  ', level=0)
    return tree

def compute_report(members, fees_raw, open_items, evt_parts, evt_summary,
                   items_by_member, year, today, status_changes_map):
    active_members = {mid: m for mid, m in members.items()
                      if (pd(m['joined']) is None or pd(m['joined']) <= today) and
                         (pd(m['left']) is None or pd(m['left']) > today)}
    by_class = defaultdict(int)
    for m in active_members.values():
        c = get_fee_class_on_date(m, today, status_changes_map, {})
        by_class[c] += 1
    joined_year = sum(1 for m in members.values()
                      if m['joined'] and pd(m['joined']) and pd(m['joined']).year == year)
    left_year = sum(1 for m in members.values()
                    if m['left'] and pd(m['left']) and pd(m['left']).year == year)
    fees_billed = sum(float(f['fee']) for f in fees_raw if float(f['fee']) > 0)
    fees_collected = 0.0
    for mid, items in items_by_member.items():
        for item in items:
            if item['kind'] == 'fee' and item['year'] == year and item['amount_original'] > 0:
                fees_collected += (item['amount_original'] - item['amount_open'])
    fees_collected = round2(fees_collected)
    open_total, open_prev = 0.0, 0.0
    for item in open_items:
        if item['kind'] not in ('credit','return_fee') and item['amount_open'] > 0:
            if item['year'] == year: open_total += item['amount_open']
            else: open_prev += item['amount_open']
    event_income = sum(e['inc_mem'] + e['inc_guest'] for e in evt_summary if pd(e['date']) <= today)
    return {
        'year': year,
        'members_total': len(active_members),
        'members_by_class': {
            'adult': by_class.get('adult',0), 'youth': by_class.get('youth',0),
            'student': by_class.get('student',0), 'pensioner': by_class.get('pensioner',0),
            'honorary': by_class.get('honorary',0), 'passive': by_class.get('passive',0)
        },
        'joined_in_year': joined_year, 'left_in_year': left_year,
        'fees_billed': round2(fees_billed), 'fees_collected': fees_collected,
        'open_total': round2(open_total), 'open_previous_years': round2(open_prev),
        'event_income': round2(event_income), 'unassigned_receipts': 0.0
    }

def compute_dupes(members):
    mids = sorted(members.keys())
    name_map = {}
    email_map = defaultdict(list)
    for mid in mids:
        m = members[mid]
        name_map[mid] = norm_name(f"{m['first_name']} {m['last_name']}")
        if m['email']: email_map[m['email'].lower()].append(mid)
    email_dupes = set()
    for em, ms in email_map.items():
        if len(ms) > 1:
            for i in range(len(ms)):
                for j in range(i+1, len(ms)):
                    email_dupes.add((min(ms[i],ms[j]), max(ms[i],ms[j])))
    bn_map = defaultdict(list)
    for mid in mids:
        if members[mid].get('birth_date'):
            bn_map[(members[mid]['birth_date'], name_map[mid])].append(mid)
    name_dupes = set()
    for key, ms in bn_map.items():
        if len(ms) > 1:
            for i in range(len(ms)):
                for j in range(i+1, len(ms)):
                    name_dupes.add((min(ms[i],ms[j]), max(ms[i],ms[j])))
    result = []
    for a, b in email_dupes: result.append((a, b, 'email'))
    for a, b in name_dupes:
        if (a, b) not in email_dupes: result.append((a, b, 'name_birth'))
    return sorted(result, key=lambda x: (x[0], x[1]))

def anonymize_member(m, is_deleted=False):
    m2 = dict(m)
    if is_deleted:
        m2['first_name'] = 'deleted'
    else:
        m2['first_name'] = ''
    m2['last_name'] = ''
    m2['street'] = ''
    m2['zip'] = ''
    m2['city'] = ''
    m2['email'] = ''
    m2['iban'] = ''
    return m2

def main(input_dir, output_dir):
    config = read_config(input_dir)
    year = int(config['year'])
    today = pd(config['today'])
    return_fee_val = float(config.get('return_fee', 10))
    family_cap = float(config.get('family_cap', 100))
    fees_cfg = config.get('fees', config.get('fee_structure', {}))
    collection_date = pd(config.get('collection_date', ''))
    members_raw = read_csv_file(os.path.join(input_dir, 'members.csv'))
    changes_raw = read_csv_file(os.path.join(input_dir, 'member_changes.csv'))
    disc_raw = read_csv_file(os.path.join(input_dir, 'discounts.csv'))
    disc_map = {row['member_id']: float(row['percent']) for row in disc_raw}
    exp_raw = read_csv_file(os.path.join(input_dir, 'expenses.csv'))
    ob_raw = read_csv_file(os.path.join(input_dir, 'opening_balances.csv'))
    evt_raw = read_csv_file(os.path.join(input_dir, 'events.csv'))
    reg_raw = read_csv_file(os.path.join(input_dir, 'registrations.csv'))
    rem_prev = read_csv_file(os.path.join(input_dir, 'reminders_prev.csv'))
    rem_blk = read_csv_file(os.path.join(input_dir, 'reminder_blocks.csv'))
    credit_prev_raw = read_csv_file(os.path.join(input_dir, 'credits_prev.csv'))
    open_items_prev_raw = read_csv_file(os.path.join(input_dir, 'open_items_prev.csv'))
    mandates_raw = read_csv_file(os.path.join(input_dir, 'mandates.csv'))
    privacy_raw = read_csv_file(os.path.join(input_dir, 'privacy_requests.csv'))
    collections_prev_raw = read_csv_file(os.path.join(input_dir, 'collections_prev.csv'))
    bank_files = get_files(input_dir, 'bank')
    camt_files = get_files(input_dir, 'camt')
    members, audit_lines, rejected, status_changes_map = apply_changes(members_raw, changes_raw, today)
    fees_result = compute_fees(members, fees_cfg, year, disc_map, family_cap, status_changes_map)
    open_items = []
    items_by_member = defaultdict(list)
    # Create fee open items - combine h1 and h2 into single items
    for f in fees_result:
        if not f.get('h1_owed') and not f.get('h2_owed'): continue
        mid = f['member_id']
        total_fee = 0.0
        if f.get('h1_owed') and f.get('fee_h1', 0) > 0:
            total_fee += f['fee_h1']
        if f.get('h2_owed') and f.get('fee_h2', 0) > 0:
            total_fee += f['fee_h2']
        if total_fee > 0:
            # Use the actual fee after all reductions
            fee_after_reduction = f.get('fee', total_fee)
            item = {'member_id':mid,'year':year,'kind':'fee','date':f'{year}-01-01',
                    'amount_original':total_fee,'amount_open':fee_after_reduction}
            open_items.append(item)
            items_by_member[mid].append(item)
    # Create event open items from registrations
    events_dict = {}
    for row in evt_raw:
        events_dict[row['event_id']] = row
    for row in reg_raw:
        eid = row['event_id']
        mid = row.get('member_id', '')
        reg_at = row.get('registered_at', '')
        cancel_at = row.get('cancelled_at', '')
        if cancel_at and cancel_at.strip(): continue
        if mid:
            m = members.get(mid, {})
            eff_status = m.get('original_status', m.get('status', 'regular'))
            if eff_status == 'honorary': continue
            edate = pd(events_dict.get(eid, {}).get('date', ''))
            if edate is None: continue
            fee_member = float(events_dict[eid]['fee_member'])
            bd = pd(m.get('birth_date', ''))
            if bd and (edate - bd).days // 365 < 12: continue
            reg_date = pd(reg_at) if reg_at else today
            item = {'member_id':mid,'year':year,'kind':'event','date':edate.isoformat(),
                    'amount_original':fee_member,'amount_open':fee_member}
            open_items.append(item)
            items_by_member[mid].append(item)
    # Apply open items from previous years
    for oip in open_items_prev_raw:
        mid = oip.get('member_id', '')
        oyear = int(oip.get('year', 0))
        kind = oip.get('kind', '')
        amt = float(oip.get('amount', 0))
        if not mid or amt <= 0: continue
        if oyear >= year: continue
        item = {'member_id':mid,'year':oyear,'kind':kind,'date':f"{oyear}-01-01",
                'amount_original':amt,'amount_open':amt}
        open_items.append(item)
        items_by_member[mid].append(item)
    # Sort items by year, kind, date
    for item in open_items:
        mid = item['member_id']
        items_by_member[mid].sort(key=lambda x: (x['year'], iks(x['kind']), x['date']))
    # Apply credits from credits_prev FIRST, before bank allocation
    allocs = []
    credit_used_list = []
    for cp in credit_prev_raw:
        mid = cp.get('member_id', '')
        amt = float(cp.get('amount', 0))
        if not mid or amt <= 0: continue
        # Apply credit to first non-credit open item
        credit_amt = amt
        for other in items_by_member[mid]:
            if credit_amt <= 0: break
            if other['kind'] != 'credit' and other['amount_open'] > 0:
                alloc = min(credit_amt, other['amount_open'])
                other['amount_open'] = round2(other['amount_open'] - alloc)
                credit_amt = round2(credit_amt - alloc)
                credit_used_list.append({'member_id':mid,'amount':alloc,'date':today.isoformat()})
                allocs.append({'booking_id':'','date':today.isoformat(),'member_id':mid,'rule':'R-47',
                              'item_year':other['year'],'item_kind':other['kind'],'amount':alloc})
        # Create credit open item for remaining
        if credit_amt > 0:
            item = {'member_id':mid,'year':year,'kind':'credit','date':today.isoformat(),
                    'amount_original':credit_amt,'amount_open':credit_amt}
            open_items.append(item)
            items_by_member[mid].append(item)
    # Process bank payments
    unmatched, bank_allocs, returns, payments = process_bank(
        bank_files, camt_files, members, items_by_member, config, year, today, return_fee_val)
    allocs.extend(bank_allocs)
    # Apply any remaining credits at end
    for mid in sorted(items_by_member.keys()):
        for item in items_by_member[mid]:
            if item['kind'] == 'credit' and item['amount_open'] > 0:
                credit_amt = item['amount_open']
                for other in items_by_member[mid]:
                    if credit_amt <= 0: break
                    if other['kind'] != 'credit' and other['amount_open'] > 0:
                        alloc = min(credit_amt, other['amount_open'])
                        other['amount_open'] = round2(other['amount_open'] - alloc)
                        credit_amt = round2(credit_amt - alloc)
                        credit_used_list.append({'member_id':mid,'amount':alloc,'date':today.isoformat()})
                item['amount_open'] = round2(credit_amt)
    # Sort items again after credit application
    for item in open_items:
        mid = item['member_id']
        items_by_member[mid].sort(key=lambda x: (x['year'], iks(x['kind']), x['date']))
    returns_set = set()
    for rbid, mems in returns.items():
        returns_set.update(mems)
    credits_out = defaultdict(float)
    # Include credits from credits_prev that were applied
    for cu in credit_used_list:
        credits_out[cu['member_id']] += cu['amount']
    # Include remaining credit items
    for mid, items in items_by_member.items():
        for i in items:
            if i['kind'] == 'credit': credits_out[mid] += i['amount_open']
    credits_out_list = [[mid, fmt(round2(amt))] for mid, amt in sorted(credits_out.items()) if amt > 0]
    owed_out = defaultdict(float)
    for mid, items in items_by_member.items():
        for i in items:
            if i['amount_open'] > 0 and i['kind'] not in ('credit','return_fee'):
                owed_out[mid] += i['amount_open']
    owed_out_list = [[mid, fmt(round2(amt))] for mid, amt in sorted(owed_out.items()) if amt > 0]
    reminders, letters = compute_reminders(members, items_by_member, rem_prev, rem_blk, config, year, today, status_changes_map)
    evt_parts, evt_summary, guest_cash_events = compute_events(evt_raw, reg_raw, members, config, year, today, status_changes_map)
    journal, trial_bal, closing = compute_bookkeeping(
        members, open_items, items_by_member, allocs, exp_raw, ob_raw,
        config, year, today, return_fee_val, credit_used_list, guest_cash_events,
        allocs)
    collections = compute_collections(members, mandates_raw, config, year, today, items_by_member, returns_set, collections_prev_raw)
    report = compute_report(members, fees_result, open_items, evt_parts, evt_summary,
                           items_by_member, year, today, status_changes_map)
    privacy_log = []
    privacy_dir = os.path.join(output_dir, 'privacy')
    os.makedirs(privacy_dir, exist_ok=True)
    for pr in privacy_raw:
        req_id, req_date, mid, req_type = pr['request_id'], pr['date'], pr['member_id'], pr['type']
        req_date_pd = pd(req_date)
        if mid not in members:
            privacy_log.append([req_id, req_date, mid, req_type, 'unknown_member'])
            continue
        if req_type == 'access':
            m = members[mid]
            priv_data = {
                'member': {k: str(v) for k, v in m.items()},
                'changes': [], 'fees': [], 'allocations': [],
                'open_items': [], 'reminders': [], 'events': []
            }
            for al in audit_lines:
                if al['member_id'] == mid:
                    priv_data['changes'].append({k: str(v) for k, v in al.items()})
            for f in fees_result:
                if f['member_id'] == mid:
                    priv_data['fees'].append({k: str(v) for k, v in f.items()})
            for a in allocs:
                if a['member_id'] == mid:
                    priv_data['allocations'].append({k: str(v) for k, v in a.items()})
            for oi in open_items:
                if oi['member_id'] == mid and oi['amount_open'] > 0:
                    priv_data['open_items'].append({k: str(v) for k, v in oi.items()})
            for r in reminders:
                if r['member_id'] == mid:
                    priv_data['reminders'].append({k: str(v) for k, v in r.items()})
            for ep in evt_parts:
                if ep['member_id'] == mid:
                    priv_data['events'].append({k: str(v) for k, v in ep.items()})
            write_json(os.path.join(privacy_dir, f'{mid}.json'), priv_data)
            privacy_log.append([req_id, req_date, mid, req_type, 'done'])
        elif req_type == 'delete':
            m = members[mid]
            left = pd(m.get('left', ''))
            if left and left <= req_date_pd:
                has_open = any(i['amount_open'] > 0 and i['kind'] not in ('credit','return_fee')
                              for i in items_by_member.get(mid, []))
                has_credit = any(i['kind'] == 'credit' and i['amount_open'] > 0
                                for i in items_by_member.get(mid, []))
                if not has_open and not has_credit:
                    members[mid] = anonymize_member(m, is_deleted=True)
                    audit_lines.append({'date':req_date,'change_id':req_id,'member_id':mid,
                                       'field':'*','old_value':'','new_value':'deleted'})
                    privacy_log.append([req_id, req_date, mid, req_type, 'deleted'])
                else:
                    privacy_log.append([req_id, req_date, mid, req_type, 'refused_open_items'])
            else:
                privacy_log.append([req_id, req_date, mid, req_type, 'refused_member_active'])
    write_csv(os.path.join(output_dir, 'fees.csv'),
              [[f['member_id'],f['year'],f['class_h1'],f['class_h2'],
                fmt(f['fee_h1']),fmt(f['fee_h2']),fmt(f['discount']),
                fmt(f['family_reduction']),fmt(f['fee'])] for f in fees_result],
              ['member_id','year','class_h1','class_h2','fee_h1','fee_h2','discount','family_reduction','fee'])
    # Combine allocations of same booking_id + member_id + item_kind + item_year
    combined_allocs = {}
    for a in allocs:
        key = (a['booking_id'], a['member_id'], a['item_year'], a['item_kind'])
        if key not in combined_allocs:
            combined_allocs[key] = a
        else:
            combined_allocs[key]['amount'] = round2(combined_allocs[key]['amount'] + a['amount'])
    alloc_rows = []
    for a in combined_allocs.values():
        alloc_rows.append([a['booking_id'],a['date'],a['member_id'],a['rule'],
                          str(a['item_year']),a['item_kind'],fmt(a['amount'])])
    alloc_rows.sort(key=lambda x: (x[1] or '', x[0] or '', x[2] or '', x[3] or '', x[4] or '', iks(x[5]) if x[5] in {"fee","event","return_fee","reminder_fee","credit"} else 99))
    write_csv(os.path.join(output_dir, 'allocations.csv'), alloc_rows,
              ['booking_id','date','member_id','rule','item_year','item_kind','amount'])
    write_csv(os.path.join(output_dir, 'credits.csv'), credits_out_list,
              ['member_id','amount'])
    write_csv(os.path.join(output_dir, 'owed.csv'), owed_out_list,
              ['member_id','amount'])
    open_rows = []
    for item in open_items:
        if item['kind'] not in ('credit',) or item['amount_open'] > 0:
            open_rows.append([item['member_id'],item['year'],item['kind'],item['date'],
                            fmt(item['amount_original']),fmt(item['amount_open'])])
    open_rows.sort(key=lambda x: (x[0],x[1],iks(x[2]),x[3]))
    write_csv(os.path.join(output_dir, 'open_items.csv'), open_rows,
              ['member_id','year','kind','date','amount_original','amount_open'])
    write_csv(os.path.join(output_dir, 'reminders.csv'),
              [[r['member_id'],r['year'],r['level'],fmt(r['open_amount']),fmt(r['fee'])] for r in reminders],
              ['member_id','year','level','open_amount','fee'])
    letters_dir = os.path.join(output_dir, 'letters')
    os.makedirs(letters_dir, exist_ok=True)
    for mid, content_l in letters.items():
        with open(os.path.join(letters_dir, f'{mid}.txt'), 'w') as f: f.write(content_l)
    write_csv(os.path.join(output_dir, 'journal.csv'),
              [[e['entry_id'],e['date'],e['debit'],e['credit'],fmt(e['amount']),e['text']] for e in journal],
              ['entry_id','date','debit','credit','amount','text'])
    trial_rows = []
    for acc, tb in sorted(trial_bal.items()):
        trial_rows.append([acc,fmt(tb['debit']),fmt(tb['credit']),fmt(tb['debit']-tb['credit'])])
    write_csv(os.path.join(output_dir, 'trial_balance.csv'), trial_rows,
              ['account','debit','credit','balance'])
    write_json(os.path.join(output_dir, 'closing.json'), closing)
    if collection_date:
        pain_tree = generate_pain008(members, mandates_raw, collections, config, year, today, collection_date)
        if pain_tree:
            ET.indent(pain_tree, space='  ', level=0)
            pain_tree.write(os.path.join(output_dir, 'pain008.xml'), encoding='utf-8', xml_declaration=True)
    write_csv(os.path.join(output_dir, 'collections.csv'),
              [[c['mandate_id'],c['member_id'],c['sequence'],fmt(c['amount'])] for c in collections],
              ['mandate_id','member_id','sequence','amount'])
    write_csv(os.path.join(output_dir, 'event_participants.csv'),
              [[p['event_id'],p['reg_id'],p['member_id'],p['guest_name'],
                p['status'],fmt(p['fee'])] for p in evt_parts],
              ['event_id','reg_id','member_id','guest_name','status','fee'])
    write_csv(os.path.join(output_dir, 'events_summary.csv'),
              [[e['event_id'],e['name'],e['date'],e['capacity'],e['places'],
                e['waitlist'],fmt(e['inc_mem']),fmt(e['inc_guest'])] for e in evt_summary],
              ['event_id','name','date','capacity','places_taken','waitlist','income_members','income_guests'])
    write_json(os.path.join(output_dir, 'report.json'), report)
    dupes = compute_dupes(members)
    write_csv(os.path.join(output_dir, 'duplicates.csv'),
              [[d[0],d[1],d[2]] for d in dupes],
              ['member_id_a','member_id_b','reason'])
    write_csv(os.path.join(output_dir, 'audit.csv'),
              [[a['date'],a['change_id'],a['member_id'],a['field'],a['old_value'],a['new_value']] for a in audit_lines],
              ['date','change_id','member_id','field','old_value','new_value'])
    write_csv(os.path.join(output_dir, 'rejected_changes.csv'),
              [[r['change_id'],r['member_id'],r['field'],r['reason']] for r in rejected],
              ['change_id','member_id','field','reason'])
    write_csv(os.path.join(output_dir, 'unmatched.csv'),
              [[u['booking_id'],u['date'],u['amount'],u['sender'],u['reference'],u['reason']] for u in unmatched],
              ['booking_id','date','amount','sender','reference','reason'])
    members_rows = []
    for mid in sorted(members.keys()):
        m = members[mid]
        is_deleted = (m.get('first_name') == 'deleted')
        if is_deleted:
            m = anonymize_member(m, is_deleted=True)
        members_rows.append([mid, m['first_name'], m['last_name'], m.get('birth_date',''),
                            m.get('street',''), m.get('zip',''), m.get('city',''),
                            m.get('email',''), m.get('iban',''), m.get('family_id',''),
                            m['status'], m.get('joined',''), m.get('left','')])
    write_csv(os.path.join(output_dir, 'members_current.csv'), members_rows,
              ['member_id','first_name','last_name','birth_date','street','zip','city',
               'email','iban','family_id','status','joined','left'])
    write_csv(os.path.join(output_dir, 'privacy_log.csv'), privacy_log,
              ['request_id','date','member_id','type','result'])

if __name__ == '__main__':
    if len(sys.argv) != 3:
        print("Usage: python club_admin.py <input_dir> <output_dir>", file=sys.stderr)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
