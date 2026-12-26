#!/usr/bin/env python3
"""Club administration program."""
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
    for a,o in [("ä","ae"),("ö","oe"),("ü","ue"),("ß","ss")]:
        s = s.replace(a, o)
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

def pt(s):
    if not s or s.strip() == "": return None
    try: return datetime.strptime(s.strip(), "%Y-%m-%dT%H:%M:%S")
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

def get_fee_class(member, date, changes_map):
    mid = member["member_id"]
    status = member.get("_orig_status", member["status"])
    if mid in changes_map:
        for ch in changes_map[mid]:
            ch_date = pd(ch["date"])
            if ch_date is not None and ch_date <= date and ch["field"] == "status":
                status = ch["new_value"]
    if status == "honorary": return "honorary"
    if status == "passive": return "passive"
    bd = pd(member["birth_date"]) if member.get("birth_date") else None
    if bd is None: return "adult"
    age = date.year - bd.year
    if age < 18: return "youth"
    if status == "student": return "student"
    if status == "pensioner" or age >= 65: return "pensioner"
    return "adult"

def apply_changes(members_raw, changes_raw, today):
    members = {row["member_id"]: dict(row) for row in members_raw}
    valid_fields = {"first_name","last_name","birth_date","street","zip","city","email","iban","family_id","status","joined","left"}
    audit_lines, rejected = [], []
    changes_map = defaultdict(list)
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
        if field == "status" and "_orig_status" not in members[mid]:
            members[mid]["_orig_status"] = old
        changes_map[mid].append(ch)
        audit_lines.append({"date":cdate.isoformat(),"change_id":ch["change_id"],"member_id":mid,"field":field,"old_value":old,"new_value":ch["new_value"]})
    for m in members.values():
        if "_orig_status" not in m: m["_orig_status"] = m["status"]
    return members, audit_lines, rejected, changes_map

def compute_fees(members, fees_cfg, year, disc_map, family_cap, changes_map):
    mf = {}
    for mid, m in members.items():
        h1c = get_fee_class(m, datetime(year,1,1).date(), changes_map)
        h2c = get_fee_class(m, datetime(year,7,1).date(), changes_map)
        joined = pd(m["joined"]); left = pd(m["left"])
        h1_owed = h2_owed = False
        h1_f = h2_f = 0.0
        h1s, h1e = datetime(year,1,1).date(), datetime(year,6,30).date()
        h2s, h2e = datetime(year,7,1).date(), datetime(year,12,31).date()
        if joined is None or joined <= h1e:
            if left is None or left >= h1s:
                h1_owed = True
                h1_f = fees_cfg.get(h1c, 120) / 2.0
        if joined is None or joined <= h2e:
            if left is None or left >= h2s:
                h2_owed = True
                h2_f = fees_cfg.get(h2c, 120) / 2.0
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
        if m["family_id"]: families[m["family_id"]].append(mid)
    for fid, mids in families.items():
        if len(mids) <= 1: continue
        mids_sorted = sorted(mids, key=lambda x: (members[x]["birth_date"], x), reverse=True)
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
    for mid, m in members.items():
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

def find_member_by_family(reference, sender, members):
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

def process_bank(bank_files, camt_files, members, items_by_member, open_items_list, config, year, today, return_fee_val, changes_map):
    all_lines = []
    seen_bids = {}

    for f in bank_files:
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

    for f in camt_files:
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
                            open_items_list.append({
                                'member_id':low, 'year':bdate.year if bdate else year,
                                'kind':'return_fee', 'date':bdate.isoformat() if bdate else '',
                                'amount_original':return_fee_val, 'amount_open':return_fee_val
                            })
                            items_by_member[low].append(open_items_list[-1])
                            items_by_member[low].sort(key=lambda x: (x['year'], iks(x['kind']), x['date']))
                        allocs.append({'booking_id':bid,'date':bdate.isoformat() if bdate else '',
                                      'member_id':'','rule':'R-48','item_year':year,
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
            fm_result = find_member_by_family(reference, sender, members)
            if isinstance(fm_result, list) and len(fm_result) > 0:
                first_item = fm_result[0]
                if first_item.startswith('M') and first_item in members:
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
            if rule == 'R-45':
                for i, mem_id in enumerate(matched):
                    if remaining <= 0: break
                    for item in items_by_member[mem_id]:
                        if remaining <= 0: break
                        if item['amount_open'] > 0:
                            alloc = min(remaining, item['amount_open'])
                            item['amount_open'] = round2(item['amount_open'] - alloc)
                            remaining = round2(remaining - alloc)
                            allocs.append({'booking_id':bid,'date':bdate.isoformat() if bdate else '',
                                          'member_id':mem_id,'rule':rule,
                                          'item_year':item['year'],'item_kind':item['kind'],'amount':alloc})
                            member_allocs.append((mem_id, alloc, rule))
                    if i == len(matched)-1 and remaining > 0:
                        allocs.append({'booking_id':bid,'date':bdate.isoformat() if bdate else '',
                                      'member_id':mem_id,'rule':rule,
                                      'item_year':year,'item_kind':'credit','amount':remaining})
                        open_items_list.append({'member_id':mem_id,'year':year,
                                               'kind':'credit','date':bdate.isoformat() if bdate else '',
                                               'amount_original':remaining,'amount_open':remaining})
                        items_by_member[mem_id].append(open_items_list[-1])
                        items_by_member[mem_id].sort(key=lambda x: (x['year'], iks(x['kind']), x['date']))
                        member_allocs.append((mem_id, remaining, rule))
            else:
                for mem_id in matched:
                    if remaining <= 0: break
                    # First try to allocate against non-credit items (fees, events, etc.)
                    fee_allocs = []
                    for item in items_by_member[mem_id]:
                        if remaining <= 0: break
                        if item['amount_open'] > 0 and item['kind'] not in ('credit',):
                            alloc = min(remaining, item['amount_open'])
                            item['amount_open'] = round2(item['amount_open'] - alloc)
                            remaining = round2(remaining - alloc)
                            fee_allocs.append({'item_year':item['year'],'item_kind':item['kind'],'amount':alloc})
                            member_allocs.append((mem_id, alloc, rule))
                    if fee_allocs:
                        # Sum up all fee allocations into one row
                        total_fee = sum(fa['amount'] for fa in fee_allocs)
                        allocs.append({'booking_id':bid,'date':bdate.isoformat() if bdate else '',
                                      'member_id':mem_id,'rule':rule,
                                      'item_year':fee_allocs[0]['item_year'],'item_kind':fee_allocs[0]['item_kind'],'amount':total_fee})
                    if remaining > 0:
                        allocs.append({'booking_id':bid,'date':bdate.isoformat() if bdate else '',
                                      'member_id':mem_id,'rule':rule,
                                      'item_year':year,'item_kind':'credit','amount':remaining})
                        open_items_list.append({'member_id':mem_id,'year':year,
                                               'kind':'credit','date':bdate.isoformat() if bdate else '',
                                               'amount_original':remaining,'amount_open':remaining})
                        items_by_member[mem_id].append(open_items_list[-1])
                        items_by_member[mem_id].sort(key=lambda x: (x['year'], iks(x['kind']), x['date']))
                        member_allocs.append((mem_id, remaining, rule))
            payments[bid] = member_allocs
        else:
            unmatched.append({'booking_id':bid,'date':bdate.isoformat() if bdate else '',
                             'amount':fmt(amount),'sender':sender,'reference':reference,'reason':'no_match'})

    return all_lines, unmatched, allocs, returns, payments

def compute_reminders(members, items_by_member, rem_prev, rem_blk, config, year, today, changes_map):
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

def compute_events(evt_raw, reg_raw, members, config, year, today, changes_map):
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
        if edate_pd is None or edate_pd > today: continue
        for p in evt['participants']:
            fee = 0.0
            if p['status'] in ('place', 'cancelled_late'):
                if p['member_id']:
                    m = members.get(p['member_id'], {})
                    eff_status = m.get('status', 'regular')
                    if eff_status == 'honorary': fee = 0.0
                    else:
                        fee = evt['fee_member']
                        bd = pd(m.get('birth_date', ''))
                        if bd and edate_pd and (edate_pd - bd).days // 365 < 12: fee = 0.0
                elif p['guest_name']:
                    fee = evt['fee_guest']
                    if p.get('guest_birth_date'):
                        gdb = pd(p['guest_birth_date'])
                        if gdb and edate_pd and (edate_pd - gdb).days // 365 < 12: fee = 0.0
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
                        config, year, today, return_fee_val, credit_used_start, credit_used_end, guest_cash_events):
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
    for a in allocations:
        if a['item_kind'] == 'credit': credit_groups[a['booking_id']] += a['amount']
        else: payment_groups[a['booking_id']] += a['amount']

    for bid, total in payment_groups.items():
        add_entry('', '1020', '1100', total, f"Payment {bid}")
    for bid, amt in credit_groups.items():
        if amt > 0: add_entry('', '1020', '2000', amt, f"Credit {bid}")

    for cu in credit_used_start + credit_used_end:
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

def compute_collections(allocations, items_by_member):
    collections = []
    for a in allocations:
        if a['item_kind'] in ('credit','return_fee'): continue
        mid = a['member_id']
        if not mid: continue
        for item in items_by_member.get(mid, []):
            if item['kind'] == a['item_kind'] and str(item['year']) == str(a['item_year']):
                if a['amount'] > 0:
                    collections.append({'reference':item.get('reference',''),'member_id':mid,
                                       'type':'RCUR','amount':a['amount']})
                break
    return collections

def generate_pain008(members, reminders, allocations, config, year, today):
    root = ET.Element('Document')
    ghdr = ET.SubElement(root, 'GrpHdr')
    ET.SubElement(ghdr, 'CreDtTm').text = today.strftime('%Y-%m-%dT%H:%M:%S')
    ET.SubElement(ghdr, 'NbOfTxs').text = str(len(reminders))
    ctrl_sum = sum(r['fee'] for r in reminders)
    ET.SubElement(ghdr, 'CtrlSum').text = fmt(ctrl_sum)
    pmt_inf = ET.SubElement(root, 'PmtInf')
    ET.SubElement(pmt_inf, 'PmtInfId').text = f"REM-{year}"
    ET.SubElement(pmt_inf, 'PmtMtd').text = 'TRF'
    ET.SubElement(pmt_inf, 'BktoNbOfTxs').text = str(len(reminders))
    ET.SubElement(pmt_inf, 'BktoCtrlSum').text = fmt(ctrl_sum)
    ET.SubElement(pmt_inf, 'PmtTpInf').text = ''
    ET.SubElement(pmt_inf, 'ReqdColltnDt').text = today.strftime('%Y-%m-%d')
    ET.SubElement(pmt_inf, 'FRST').text = today.strftime('%Y-%m-%d')
    ET.SubElement(pmt_inf, 'RCUR').text = today.strftime('%Y-%m-%d')
    for r in reminders:
        mid = r['member_id']
        m = members.get(mid, {})
        if not m or not m.get('iban'): continue
        tx = ET.SubElement(pmt_inf, 'CdtTrfTxInf')
        ET.SubElement(tx, 'PmtId').text = f"REM-{mid}-{year}"
        ET.SubElement(tx, 'InstdAmt', Ccy='CHF').text = fmt(r['fee'])
        cdtr = ET.SubElement(tx, 'CdtrPty')
        ET.SubElement(cdtr, 'Nm').text = 'SC Example'
        cdtr_acct = ET.SubElement(tx, 'CdtrAgt')
        ET.SubElement(cdtr_acct, 'FinInstnId')
        dbtr = ET.SubElement(tx, 'DbtrPty')
        ET.SubElement(dbtr, 'Nm').text = f"{m['first_name']} {m['last_name']}"
        dbtr_acct = ET.SubElement(tx, 'DbtrAgt')
        ET.SubElement(dbtr_acct, 'FinInstnId')
        rem = ET.SubElement(tx, 'RmtInf')
        ET.SubElement(rem, 'Ustrd').text = f"M{mid}-{year}"
    tree = ET.ElementTree(root)
    return tree

def compute_report(members, fees_raw, allocations, open_items, evt_parts, evt_summary,
                   exp_raw, ob_raw, items_by_member, year, today, changes_map):
    active_members = {mid: m for mid, m in members.items()
                      if m['status'] == 'honorary' or
                      (pd(m['joined']) is None or pd(m['joined']) <= today) and
                      (pd(m['left']) is None or pd(m['left']) > today)}
    by_class = defaultdict(int)
    for m in active_members.values():
        c = m['status']
        if c not in ('honorary','passive'):
            bd = pd(m['birth_date']) if m.get('birth_date') else None
            if bd:
                age = today.year - bd.year
                if age < 18: c = 'youth'
                elif age >= 65: c = 'pensioner'
                else: c = 'adult'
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
    unassigned = sum(item['amount_open'] for item in open_items if item['kind'] == 'credit')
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
        'event_income': round2(event_income), 'unassigned_receipts': round2(unassigned)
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

def main(input_dir, output_dir):
    config = read_config(input_dir)
    year = int(config['year'])
    today = pd(config['today'])
    return_fee_val = float(config.get('return_fee', 10))
    family_cap = float(config.get('family_cap', 100))
    fees_cfg = config.get('fees', config.get('fee_structure', {}))

    members_raw = read_csv_file(os.path.join(input_dir, 'members.csv'))
    changes_raw = read_csv_file(os.path.join(input_dir, 'member_changes.csv'))
    if not changes_raw: changes_raw = read_csv_file(os.path.join(input_dir, 'changes.csv'))
    disc_raw = read_csv_file(os.path.join(input_dir, 'discounts.csv'))
    disc_map = {row['member_id']: float(row['percent']) for row in disc_raw}
    exp_raw = read_csv_file(os.path.join(input_dir, 'expenses.csv'))
    ob_raw = read_csv_file(os.path.join(input_dir, 'opening_balances.csv'))
    evt_raw = read_csv_file(os.path.join(input_dir, 'events.csv'))
    reg_raw = read_csv_file(os.path.join(input_dir, 'registrations.csv'))
    rem_prev = read_csv_file(os.path.join(input_dir, 'reminders_prev.csv'))
    rem_blk = read_csv_file(os.path.join(input_dir, 'reminder_blocks.csv'))
    if not rem_blk: rem_blk = read_csv_file(os.path.join(input_dir, 'reminders_blocked.csv'))
    credit_prev = read_csv_file(os.path.join(input_dir, 'credits_prev.csv'))
    open_items_prev_raw = read_csv_file(os.path.join(input_dir, 'open_items_prev.csv'))
    mandates_raw = read_csv_file(os.path.join(input_dir, 'mandates.csv'))
    privacy_raw = read_csv_file(os.path.join(input_dir, 'privacy_requests.csv'))

    bank_files = get_files(input_dir, 'bank')
    camt_files = get_files(input_dir, 'camt')

    members, audit_lines, rejected, changes_map = apply_changes(members_raw, changes_raw, today)

    fees_result = compute_fees(members, fees_cfg, year, disc_map, family_cap, changes_map)

    open_items = []
    items_by_member = defaultdict(list)

    for f in fees_result:
        if not f.get('h1_owed') and not f.get('h2_owed'): continue
        if f.get('h1_owed'):
            amt = f.get('fee_h1', 0.0)
            if amt > 0:
                item = {'member_id':f['member_id'],'year':year,'kind':'fee','date':f'{year}-01-01',
                        'amount_original':amt,'amount_open':amt,'half':1,'fee_class':f.get('class_h1','')}
                open_items.append(item)
                items_by_member[f['member_id']].append(item)
        if f.get('h2_owed'):
            amt = f.get('fee_h2', 0.0)
            if amt > 0:
                item = {'member_id':f['member_id'],'year':year,'kind':'fee','date':f'{year}-07-01',
                        'amount_original':amt,'amount_open':amt,'half':2,'fee_class':f.get('class_h2','')}
                open_items.append(item)
                items_by_member[f['member_id']].append(item)

    for cp in credit_prev:
        mid = cp.get('member_id', '')
        amt = float(cp.get('amount', 0))
        if not mid or amt <= 0: continue
        item = {'member_id':mid,'year':year,'kind':'credit','date':'2026-01-01',
                'amount_original':amt,'amount_open':amt,
                'reference':f"credits_prev_{mid}",'half':0}
        open_items.append(item)
        items_by_member[mid].append(item)

    for oip in open_items_prev_raw:
        mid = oip.get('member_id', '')
        oyear = int(oip.get('year', 0))
        kind = oip.get('kind', '')
        amt = float(oip.get('amount', 0))
        if not mid or amt <= 0: continue
        if oyear >= year: continue
        item = {'member_id':mid,'year':oyear,'kind':kind,'date':f"{oyear}-01-01",
                'amount_original':amt,'amount_open':amt,
                'reference':f"open_items_prev_{mid}_{oyear}_{kind}",'half':0}
        open_items.append(item)
        items_by_member[mid].append(item)

    for item in open_items:
        mid = item['member_id']
        items_by_member[mid].sort(key=lambda x: (x['year'], iks(x['kind']), x['date']))

    bank_lines, unmatched, allocations, returns, payments = process_bank(
        bank_files, camt_files, members, items_by_member, open_items, config, year, today, return_fee_val, changes_map)

    credit_used_start, credit_used_end = [], []
    for bid, member_allocs in payments.items():
        for mem_id, alloc_amt, rule in member_allocs:
            if rule == 'R-45':
                for item in items_by_member[mem_id]:
                    if item['amount_open'] < item['amount_original'] and item['kind'] not in ('credit','return_fee'):
                        credit_used_start.append({'member_id':mem_id,'amount':alloc_amt,'date':''})
                        break

    credits_out = defaultdict(float)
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

    reminders, letters = compute_reminders(members, items_by_member, rem_prev, rem_blk, config, year, today, changes_map)
    evt_parts, evt_summary, guest_cash_events = compute_events(evt_raw, reg_raw, members, config, year, today, changes_map)
    journal, trial_bal, closing = compute_bookkeeping(
        members, open_items, items_by_member, allocations, exp_raw, ob_raw,
        config, year, today, return_fee_val, credit_used_start, credit_used_end, guest_cash_events)
    collections = compute_collections(allocations, items_by_member)
    report = compute_report(members, fees_result, allocations, open_items, evt_parts, evt_summary,
                           exp_raw, ob_raw, items_by_member, year, today, changes_map)

    write_csv(os.path.join(output_dir, 'fees.csv'),
              [[f['member_id'],f['year'],f['class_h1'],f['class_h2'],
                fmt(f['fee_h1']),fmt(f['fee_h2']),fmt(f['discount']),
                fmt(f['family_reduction']),fmt(f['fee'])] for f in fees_result],
              ['member_id','year','class_h1','class_h2','fee_h1','fee_h2','discount','family_reduction','fee'])

    alloc_rows = []
    for a in allocations:
        alloc_rows.append([a['booking_id'],a['date'],a['member_id'],a['rule'],
                          str(a['item_year']),a['item_kind'],a['amount']])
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
        trial_rows.append([acc,fmt(tb['debit']),fmt(tb['credit']),fmt(tb['credit']-tb['debit'])])
    write_csv(os.path.join(output_dir, 'trial_balance.csv'), trial_rows,
              ['account','debit','credit','balance'])

    write_json(os.path.join(output_dir, 'closing.json'), closing)

    pain_tree = generate_pain008(members, reminders, allocations, config, year, today)
    ET.indent(pain_tree, space='  ', level=0)
    pain_tree.write(os.path.join(output_dir, 'pain008.xml'), encoding='utf-8', xml_declaration=True)

    write_csv(os.path.join(output_dir, 'collections.csv'),
              [[c['reference'],c['member_id'],c['type'],fmt(c['amount'])] for c in collections],
              ['reference','member_id','type','amount'])

    write_csv(os.path.join(output_dir, 'event_participants.csv'),
              [[p['event_id'],p['reg_id'],p['member_id'],p['guest_name'],
                p['status'],fmt(p['fee']),p['event_date'],p['registered_at']] for p in evt_parts],
              ['event_id','reg_id','member_id','guest_name','status','fee','event_date','registered_at'])

    write_csv(os.path.join(output_dir, 'events_summary.csv'),
              [[e['event_id'],e['name'],e['date'],e['capacity'],e['places'],
                e['waitlist'],fmt(e['inc_mem']),fmt(e['inc_guest'])] for e in evt_summary],
              ['event_id','name','date','capacity','places','waitlist','inc_mem','inc_guest'])

    write_json(os.path.join(output_dir, 'report.json'), report)

    privacy_dir = os.path.join(output_dir, 'privacy')
    os.makedirs(privacy_dir, exist_ok=True)
    for mid, m in members.items():
        if m['status'] in ('honorary','passive'): continue
        if pd(m['left']) and pd(m['left']) > today: continue
        if pd(m['joined']) is None or pd(m['joined']) > today: continue
        privacy_data = {'member_id':mid,'first_name':m['first_name'],'last_name':m['last_name'],
                        'status':m['status'],'birth_date':m.get('birth_date',''),
                        'joined':m.get('joined',''),'left':m.get('left','')}
        write_json(os.path.join(privacy_dir, f'{mid}.json'), privacy_data)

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
        members_rows.append([mid, m['first_name'], m['last_name'], m.get('birth_date',''),
                            m.get('street',''), m.get('zip',''), m.get('city',''),
                            m.get('email',''), m.get('iban',''), m.get('family_id',''),
                            m['status'], m.get('joined',''), m.get('left','')])
    write_csv(os.path.join(output_dir, 'members_current.csv'), members_rows,
              ['member_id','first_name','last_name','birth_date','street','zip','city',
               'email','iban','family_id','status','joined','left'])

    privacy_log = []
    for pr in privacy_raw:
        privacy_log.append([pr['request_id'],pr['date'],pr['member_id'],pr['type']])
    write_csv(os.path.join(output_dir, 'privacy_log.csv'), privacy_log,
              ['request_id','date','member_id','type'])

if __name__ == '__main__':
    if len(sys.argv) != 3:
        print("Usage: python club_admin.py <input_dir> <output_dir>", file=sys.stderr)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
