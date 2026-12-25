#!/usr/bin/env python3
"""Club Administration System"""
import csv, json, os, re, sys, math, xml.etree.ElementTree as ET
from collections import defaultdict
from datetime import datetime, date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from io import StringIO
from http.server import HTTPServer, BaseHTTPRequestHandler
import unicodedata

def round2(v):
    return float(Decimal(str(v)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

def fmt(v):
    return "{:.2f}".format(v)

def normalize_text(text):
    if not text: return ""
    s = text.lower()
    s = s.replace("\u00e4","ae").replace("\u00f6","oe").replace("\u00fc","ue").replace("\u00df","ss")
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s

def levenshtein(s1, s2):
    if len(s1) < len(s2): return levenshtein(s2, s1)
    if len(s2) == 0: return len(s1)
    pr = list(range(len(s2)+1))
    for i,c1 in enumerate(s1):
        cr = [i+1]
        for j,c2 in enumerate(s2):
            cr.append(min(pr[j+1]+1, cr[j]+1, pr[j]+(c1!=c2)))
        pr = cr
    return pr[-1]

def parse_date(s):
    if not s or s.strip() == "": return None
    try: return datetime.strptime(s.strip(), "%Y-%m-%d").date()
    except: return None

def parse_datetime(s):
    if not s or s.strip() == "": return None
    try: return datetime.strptime(s.strip(), "%Y-%m-%dT%H:%M:%S")
    except: return None

def read_csv_file(fp):
    if not os.path.exists(fp): return []
    with open(fp, "r", encoding="utf-8") as f: content = f.read()
    if not content.strip(): return []
    return [dict(r) for r in csv.DictReader(StringIO(content))]

def write_csv_file(fp, rows, fns):
    d = os.path.dirname(fp)
    if d: os.makedirs(d, exist_ok=True)
    with open(fp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fns, lineterminator="\n")
        w.writeheader()
        for row in rows: w.writerow({k: row.get(k,"") for k in fns})

def write_json_file(fp, data):
    d = os.path.dirname(fp)
    if d: os.makedirs(d, exist_ok=True)
    with open(fp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")

def write_text_file(fp, text):
    d = os.path.dirname(fp)
    if d: os.makedirs(d, exist_ok=True)
    with open(fp, "w", encoding="utf-8") as f: f.write(text)

def extract_member_id_from_text(text):
    if not text: return []
    matches = []
    for m in re.finditer(r"(?<![a-zA-Z0-9])M([\s\-]?)([0-9]+)(?![a-zA-Z0-9])", text):
        matches.append("M" + m.group(2).zfill(4))
    return matches

def item_kind_order(kind):
    return {"fee":0,"event":1,"return_fee":2,"reminder_fee":3}.get(kind, 4)

def main():
    if len(sys.argv) < 3:
        print("Usage: python club_admin.py <input_dir> <output_dir> [serve <port>]", file=sys.stderr)
        sys.exit(1)
    mode = sys.argv[1]
    input_dir = sys.argv[2]
    output_dir = sys.argv[3] if len(sys.argv) > 3 else None
    if mode == "serve":
        port = int(sys.argv[4])
        batch_run(input_dir, output_dir)
        serve_mode(output_dir, port)
    else:
        if output_dir is None:
            print("Missing output directory", file=sys.stderr); sys.exit(1)
        batch_run(input_dir, output_dir)

def load_config(input_dir):
    p = os.path.join(input_dir, "config.json")
    if not os.path.exists(p):
        print("Missing required file: config.json", file=sys.stderr); sys.exit(2)
    with open(p, "r", encoding="utf-8") as f: return json.load(f)

def apply_member_changes(members_raw, member_changes, today):
    members = {m["member_id"]: dict(m) for m in members_raw}
    sc = sorted(member_changes, key=lambda c: (c.get("date",""), c.get("change_id","")))
    audit_lines, rejected = [], []
    valid_fields = ["first_name","last_name","birth_date","street","zip","city","email","iban","family_id","status","joined","left"]
    for ch in sc:
        cid = ch.get("change_id","")
        cd = parse_date(ch.get("date",""))
        mid = ch.get("member_id","")
        fld = ch.get("field","")
        nv = ch.get("new_value","").strip()
        if cd is None or cd > today:
            rejected.append({"change_id":cid,"member_id":mid,"field":fld,"reason":"future_date"})
            continue
        if mid not in members:
            rejected.append({"change_id":cid,"member_id":mid,"field":fld,"reason":"unknown_member"})
            continue
        if fld not in valid_fields or fld == "member_id":
            rejected.append({"change_id":cid,"member_id":mid,"field":fld,"reason":"unknown_field"})
            continue
        ov = members[mid].get(fld, "")
        members[mid][fld] = nv
        audit_lines.append({"date":ch.get("date",""),"change_id":cid,"member_id":mid,"field":fld,"old_value":ov,"new_value":nv})
    return members, rejected, audit_lines

def compute_fees(members, config, discounts, year):
    fc = config["fees"]; fcap = config["family_cap"]
    dm = {(d["member_id"],d["year"]): int(d["percent"]) for d in discounts}
    fm = defaultdict(list)
    for mid,m in members.items():
        fid = m.get("family_id","").strip()
        if fid: fm[fid].append(mid)
    fee_rows = []
    for mid in sorted(members.keys()):
        m = members[mid]
        bd = parse_date(m.get("birth_date",""))
        jo = parse_date(m.get("joined",""))
        le = parse_date(m.get("left",""))
        if not jo: continue
        h1s,h1e = date(year,1,1), date(year,6,30)
        h2s,h2e = date(year,7,1), date(year,12,31)
        fh1 = first_active(jo, le, h1s, h1e)
        fh2 = first_active(jo, le, h2s, h2e)
        f1,f2 = 0.0, 0.0
        c1,c2 = "",""
        if fh1 is not None:
            c1 = fee_class(m, fh1); f1 = fc.get(c1,120)/2.0
        if fh2 is not None:
            c2 = fee_class(m, fh2); f2 = fc.get(c2,120)/2.0
        af = f1+f2
        dp = dm.get((mid,str(year)),0)
        disc = round2(af*dp/100.0) if dp > 0 else 0.0
        fee_rows.append({"member_id":mid,"year":year,"class_h1":c1,"class_h2":c2,"fee_h1":f1,"fee_h2":f2,"discount":disc,"family_reduction":0.0,"fee":0.0,"joined":jo,"left":le,"birth_date":bd,"status":m.get("status",""),"family_id":m.get("family_id","").strip()})
    apply_fam_cap(fee_rows, fm, fcap)
    for r in fee_rows: r["fee"] = round2(r["fee_h1"]+r["fee_h2"]-r["discount"]-r["family_reduction"])
    dups = find_dups(members)
    return fee_rows, dups

def first_active(jo, le, hs, he):
    if jo > he: return None
    if le is not None and le < hs: return None
    f = max(jo, hs)
    return f if f <= he else None

def fee_class(m, day):
    st = m.get("status","")
    bd = parse_date(m.get("birth_date",""))
    if st == "honorary": return "honorary"
    if bd:
        by = date(day.year, bd.month, bd.day)
        age = day.year-bd.year if day>=by else day.year-bd.year-1
    else: age = 999
    if age < 18: return "youth"
    if st == "student": return "student"
    if st == "pensioner" or age >= 65: return "pensioner"
    return "adult"

def apply_fam_cap(fee_rows, fm, fcap):
    for fid, mids in fm.items():
        fr = [r for r in fee_rows if r["member_id"] in mids]
        if not fr: continue
        total = sum(r["fee_h1"]+r["fee_h2"]-r["discount"] for r in fr)
        if total <= fcap: continue
        fr.sort(key=lambda r: (r["birth_date"] or date(9999,1,1), r["member_id"]), reverse=True)
        rem = round2(total - fcap)
        for r in fr:
            if rem <= 0: break
            if r.get("status")=="honorary": continue
            red = min(r["fee_h1"]+r["fee_h2"]-r["discount"], rem)
            r["family_reduction"] = round2(r["family_reduction"]+red)
            rem = round2(rem-red)

def find_dups(members):
    dups = []; mids = sorted(members.keys())
    em = defaultdict(list)
    for mid,m in members.items():
        e = m.get("email","").strip()
        if e: em[e.lower()].append(mid)
    ed = set()
    for e, ml in em.items():
        if len(ml)>1:
            for i in range(len(ml)):
                for j in range(i+1, len(ml)):
                    a,b = sorted([ml[i],ml[j]])
                    ed.add((a,b))
    for i in range(len(mids)):
        for j in range(i+1, len(mids)):
            a,b = mids[i], mids[j]
            m1,m2 = members[a], members[b]
            bd1,bd2 = m1.get("birth_date",""), m2.get("birth_date","")
            if bd1 and bd2 and bd1==bd2:
                n1 = normalize_text(m1.get("first_name","")+" "+m1.get("last_name",""))
                n2 = normalize_text(m2.get("first_name","")+" "+m2.get("last_name",""))
                if levenshtein(n1,n2) <= 2 and (a,b) not in ed:
                    dups.append({"member_id_a":a,"member_id_b":b,"reason":"name_birth"})
    for a,b in sorted(ed):
        dups.append({"member_id_a":a,"member_id_b":b,"reason":"email"})
    seen = set(); result = []
    for d in sorted(dups, key=lambda x:(x["member_id_a"],x["member_id_b"])):
        k = (d["member_id_a"],d["member_id_b"])
        if k not in seen: seen.add(k); result.append(d)
    return result

def create_open_items(oi_prev, fees, year):
    items = []
    for oi in oi_prev:
        items.append({"member_id":oi["member_id"],"year":int(oi["year"]),"kind":oi["kind"],"date":parse_date(oi["date"]) if oi.get("date") else date(int(oi["year"]),1,1),"amount":float(oi["amount"]),"amount_open":float(oi["amount"]),"event_id":""})
    for fee in fees:
        if fee["fee"] > 0:
            jo = fee.get("joined")
            idate = max(date(year,1,1), jo) if jo else date(year,1,1)
            items.append({"member_id":fee["member_id"],"year":year,"kind":"fee","date":idate,"amount":fee["fee"],"amount_open":fee["fee"],"event_id":""})
    return items

def process_bank_lines(input_dir, members, open_items, config, year, today):
    blines = []
    for fn in sorted(f for f in os.listdir(input_dir) if f.startswith("bank_") and f.endswith(".csv")):
        fp = os.path.join(input_dir, fn)
        for row in read_csv_file(fp):
            blines.append({"booking_id":row["booking_id"],"date":parse_date(row["date"]),"amount":float(row["amount"]),"sender":row.get("sender",""),"sender_iban":row.get("sender_iban",""),"reference":row.get("reference",""),"RvslInd":False})
    for fn in sorted(f for f in os.listdir(input_dir) if f.endswith(".xml")):
        fp = os.path.join(input_dir, fn)
        blines.extend(parse_camt(fp))
    bbi = {}
    for l in blines: bbi[l["booking_id"]] = l
    all_lines = sorted(bbi.values(), key=lambda l:(l["date"] or date(9999,1,1), l["booking_id"]))
    ibm = defaultdict(list)
    for item in open_items: ibm[item["member_id"]].append(item)
    for mid in ibm: ibm[mid].sort(key=lambda i:(i["year"],item_kind_order(i["kind"]),i["date"],i.get("event_id","")))
    allocs, unmatched, credits_used, returns_list = [], [], [], []
    for line in all_lines:
        if line.get("RvslInd", False): returns_list.append(line); continue
        if line["amount"] <= 0: continue
        mm = match_payment(line["reference"], line.get("sender",""), line.get("sender_iban",""), members, config, year)
        if mm:
            mid = mm; mi = ibm.get(mid, []); rem = line["amount"]
            for item in mi:
                if rem <= 0 or item["amount_open"] <= 0: continue
                pay = min(rem, item["amount_open"])
                item["amount_open"] = round2(item["amount_open"]-pay)
                rem = round2(rem-pay)
                allocs.append({"member_id":mid,"year":item["year"],"kind":item["kind"],"date":item["date"],"amount":round2(pay),"booking_id":line["booking_id"],"payment_date":line["date"]})
            if rem > 0: credits_used.append({"member_id":mid,"amount":round2(rem),"booking_id":line["booking_id"],"payment_date":line["date"]})
        else:
            unmatched.append({"booking_id":line["booking_id"],"date":line["date"],"amount":line["amount"],"sender":line.get("sender",""),"sender_iban":line.get("sender_iban",""),"reference":line.get("reference","")})
    return all_lines, unmatched, allocs, credits_used, returns_list

def parse_camt(fp):
    lines = []
    try:
        tree = ET.parse(fp); root = tree.getroot()
        ns_m = re.match(r"\{(.+?)\}", root.tag)
        ns = ns_m.group(1) if ns_m else ""
        def find(tag, parent=None):
            if parent is None: parent = root
            return parent.find("{"+ns+"}"+tag)
        def find_all(tag, parent=None):
            if parent is None: parent = root
            return parent.findall("{"+ns+"}"+tag)
        for ntry in find_all("Ntry"):
            asr = find("AcctSvcrRef", ntry)
            nr = find("NtryRef", ntry)
            bid = (asr.text or "").strip() if asr is not None else ""
            if not bid and nr is not None: bid = (nr.text or "").strip()
            bd = find("BookgDt", ntry); bdate = None
            if bd is not None:
                dt = find("Dt", bd)
                if dt is not None: bdate = parse_date(dt.text or "")
            ae = find("Amt", ntry)
            amt = float(ae.text or "0") if ae is not None else 0.0
            cd = find("CdtDbtInd", ntry)
            if cd is not None and cd.text == "DBIT": amt = -amt
            ri = find("RvslInd", ntry)
            is_ret = (ri.text or "").lower() == "true" if ri is not None else False
            sender = sender_iban = reference = ""
            txdtls = find("NtryDtls/TxDtls", ntry)
            if txdtls is not None:
                dbtr = find("RltdPties/Dbtr", txdtls)
                if dbtr is not None:
                    nm = find("Nm", dbtr)
                    if nm is not None: sender = (nm.text or "").strip()
                    else:
                        pty = find("Pty", dbtr)
                        if pty is not None:
                            nm2 = find("Nm", pty)
                            if nm2 is not None: sender = (nm2.text or "").strip()
                da = find("RltdPties/DbtrAcct", txdtls)
                if da is not None:
                    ib = find("IBAN", da)
                    if ib is not None: sender_iban = (ib.text or "").strip()
                rm = find("RmtInf", txdtls)
                if rm is not None:
                    us = find_all("Ustrd", rm)
                    refs = [(u.text or "").strip() for u in us if u is not None]
                    reference = " ".join(refs)
            lines.append({"booking_id":bid,"date":bdate,"amount":amt,"sender":sender,"sender_iban":sender_iban,"reference":reference,"RvslInd":is_ret})
    except Exception as e: print("Warning: CAMT parse error {}: {}".format(fp, e), file=sys.stderr)
    return lines

def match_payment(reference, sender, sender_iban, members, config, year):
    mids = extract_member_id_from_text(reference)
    if len(mids) == 1 and mids[0] in members: return mids[0]
    if len(mids) > 1: return None
    for text in [normalize_text(reference), normalize_text(sender)]:
        m = re.search(r"(?:familie|family|fam)\s+(\w+)", text)
        if m:
            ln = m.group(1)
            mf = [mid for mid,m in members.items() if m.get("family_id","").strip() and normalize_text(m.get("last_name",""))==ln]
            if len(mf) == 1: return mf[0]
    if sender_iban:
        for mid,m in members.items():
            if m.get("iban","").strip() == sender_iban.strip(): return mid
    if sender:
        ns = normalize_text(sender)
        if ns:
            for mid,m in members.items():
                nn = normalize_text(m.get("first_name","")+" "+m.get("last_name",""))
                if nn and nn == ns: return mid
    nr = normalize_text(reference)
    if nr:
        for mid,m in members.items():
            nl = normalize_text(m.get("last_name",""))
            if nl and nl in nr and m.get("family_id","").strip(): return mid
    return None

def apply_credits(open_items, credits_prev, year):
    cm = defaultdict(float)
    for c in credits_prev: cm[c["member_id"]] += float(c["amount"])
    ibm = defaultdict(list)
    for item in open_items: ibm[item["member_id"]].append(item)
    for mid, ca in cm.items():
        if ca <= 0: continue
        mi = ibm.get(mid, []); rc = ca
        for item in mi:
            if rc <= 0: break
            if item["amount_open"] > 0:
                use = min(rc, item["amount_open"])
                item["amount_open"] = round2(item["amount_open"]-use)
                rc = round2(rc-use)

def has_active_mandate(mid, mandates, today):
    for m in mandates:
        if m["member_id"]==mid and m.get("status")=="active":
            s = parse_date(m.get("signed",""))
            if s and s <= today: return True
    return False

def process_reminders(members, open_items, config, reminders_prev, reminder_blocks, mandates, year, today):
    due = parse_date(config["due_date"])
    rf = config["reminder_fees"]
    blocked = set(rb["member_id"] for rb in reminder_blocks)
    pr = defaultdict(lambda: defaultdict(int))
    for rp in reminders_prev: pr[rp["member_id"]][int(rp["year"])] = max(pr[rp["member_id"]][int(rp["year"])], int(rp["level"]))
    ibm = defaultdict(list)
    for item in open_items: ibm[item["member_id"]].append(item)
    reminders, rem_items, letters = [], [], []
    for mid in sorted(members.keys()):
        m = members[mid]
        if mid in blocked: continue
        if has_active_mandate(mid, mandates, today): continue
        mi = ibm.get(mid, [])
        fi = [i for i in mi if i["kind"]=="fee" and i["year"]==year and i["amount_open"]>0]
        if not fi: continue
        oa = sum(i["amount_open"] for i in mi if i["amount_open"]>0)
        if oa < 5.00: continue
        jo = parse_date(m.get("joined",""))
        if jo and jo > due: od = (today-(jo+timedelta(days=30))).days
        else: od = (today-due).days
        if od <= 14: continue
        if od > 74: level = 3
        elif od > 44: level = 2
        else: level = 1
        pl = pr[mid].get(year, 0)
        if level > pl+1: level = pl+1
        if level <= pl: continue
        fv = float(rf.get(str(level), 0))
        reminders.append({"member_id":mid,"year":year,"level":level,"open_amount":fmt(oa),"fee":fmt(fv)})
        if fv > 0: rem_items.append({"member_id":mid,"year":year,"kind":"reminder_fee","date":today,"amount":fv,"amount_open":fv,"event_id":""})
        lt = gen_letter(m, mid, year, level, mi, fv, oa, config["creditor"]["name"])
        letters.append((mid, lt))
    return reminders, rem_items, letters

def gen_letter(member, mid, year, level, items, fee, oa, cred):
    fn = member.get("first_name","")
    ln = member.get("last_name","")
    st = member.get("street","")
    zp = member.get("zip","")
    ci = member.get("city","")
    lines = [fn+" "+ln, st, zp+" "+ci, "", "Reminder "+str(level)+" for the membership fee "+str(year), "", "Dear "+fn+" "+ln+",", "", "according to our records the following amounts are still open:"]
    for item in items:
        if item["amount_open"] > 0: lines.append("  "+str(item["year"])+" "+item["kind"]+" "+fmt(item["amount_open"]))
    if fee > 0: lines.append("  "+str(year)+" reminder_fee "+fmt(fee))
    lines.append(""); lines.append("Total: "+fmt(oa+fee)); lines.append("")
    if level == 1: lines.append("Please pay within 30 days.")
    elif level == 2: lines.append("Please pay within 14 days.")
    elif level == 3: lines.append("This is our final notice. Please pay within 10 days.")
    lines.append(""); lines.append(cred+", treasurer"); lines.append("")
    return "\n".join(lines)

def process_direct_debit(members, mandates, collections_prev, open_items, config, year, today, returns_list):
    cd = parse_date(config["collection_date"])
    pc = set(cp["mandate_id"] for cp in collections_prev)
    rm = set()
    for ret in returns_list:
        mids = extract_member_id_from_text(ret.get("reference",""))
        for mid in mids:
            if mid in members: rm.add(mid)
    am = [m for m in mandates if m.get("status")=="active" and parse_date(m.get("signed","")) and parse_date(m.get("signed",""))<=today]
    mm = defaultdict(list)
    for m in am: mm[m["member_id"]].append(m)
    bm = {}
    for mid, ml in mm.items():
        ml.sort(key=lambda x:(parse_date(x.get("signed","")) or date(0,1,1), x["mandate_id"]), reverse=True)
        bm[mid] = ml[0]
    ibm = defaultdict(list)
    for item in open_items: ibm[item["member_id"]].append(item)
    collections, p008 = [], []
    for mid, mand in sorted(bm.items()):
        m = members.get(mid)
        if not m: continue
        le = parse_date(m.get("left",""))
        if le and le < cd: continue
        mi = ibm.get(mid, [])
        to = sum(i["amount_open"] for i in mi if i["amount_open"]>0)
        if to <= 0: continue
        if mid in rm: continue
        st = "RCUR" if mand["mandate_id"] in pc else "FRST"
        collections.append({"mandate_id":mand["mandate_id"],"member_id":mid,"sequence":st,"amount":fmt(to)})
        p008.append({"mandate_id":mand["mandate_id"],"member_id":mid,"first_name":m.get("first_name",""),"last_name":m.get("last_name",""),"iban":mand.get("iban",""),"signed":m.get("signed",""),"amount":to,"seq_type":st})
    p008.sort(key=lambda x: x["member_id"])
    return collections, p008

def process_bookkeeping(members, open_items, config, fees, expenses, opening_balances, unmatched, allocs, credits_used, returns_list, rem_items, payments):
    je = []
    eid = 0
    for ob in opening_balances:
        acc = ob["account"]; bal = float(ob["balance"])
        if bal > 0:
            eid += 1; je.append((date(1,1,1),1,"Opening balance",eid,date(1,1,1),acc,"9100",fmt(bal),"Opening balance"))
        elif bal < 0:
            eid += 1; je.append((date(1,1,1),1,"Opening balance",eid,date(1,1,1),"9100",acc,fmt(abs(bal)),"Opening balance"))
    for fee in fees:
        if fee["fee"] > 0:
            eid += 1; je.append((date(1,1,1),2,"Fee "+str(fee["year"])+" "+fee["member_id"],eid,date(1,1,1),"1100","3000",fmt(fee["fee"]),"Fee "+str(fee["year"])+" "+fee["member_id"]))
    for item in rem_items:
        eid += 1; je.append((date(1,1,1),3,"Reminder fee "+item["member_id"],eid,item["date"],"1100","3100",fmt(item["amount"]),"Reminder fee "+item["member_id"]))
    for alloc in payments:
        eid += 1; je.append((date(1,1,1),5,"Payment "+alloc["booking_id"],eid,alloc.get("payment_date",date(1,1,1)),"1020","1100",fmt(alloc["amount"]),"Payment "+alloc["booking_id"]))
    for cu in credits_used:
        eid += 1; je.append((date(1,1,1),6,"Credit "+cu["booking_id"],eid,cu.get("payment_date",date(1,1,1)),"1020","2000",fmt(cu["amount"]),"Credit "+cu["booking_id"]))
        eid += 1; je.append((date(1,1,1),7,"Credit used "+cu["member_id"],eid,date(1,1,1),"2000","1100",fmt(cu["amount"]),"Credit used "+cu["member_id"]))
    for um in unmatched:
        eid += 1; je.append((date(1,1,1),8,"Unassigned "+um["booking_id"],eid,um["date"],"1020","2100",fmt(um["amount"]),"Unassigned "+um["booking_id"]))
    for ret in returns_list:
        eid += 1; je.append((date(1,1,1),9,"Return "+ret["booking_id"],eid,ret["date"],"1100","1020",fmt(abs(ret["amount"])),"Return "+ret["booking_id"]))
    for exp in expenses:
        acc = exp["account"]; amt = float(exp["amount"])
        if amt > 0:
            da = "1000" if exp.get("paid_from","")=="cash" else "1020"
            eid += 1; je.append((date(1,1,1),10,"Receipt "+exp["receipt_id"],eid,parse_date(exp["date"]) or date(1,1,1),acc,da,fmt(amt),"Receipt "+exp["receipt_id"]+" "+exp.get("text","")))
    je.sort(key=lambda e:(e[0],e[1],e[2]))
    for i in range(len(je)): je[i] = list(je[i]); je[i][3] = i+1
    at = defaultdict(lambda:{"debit":0.0,"credit":0.0})
    for e in je:
        amt = float(e[7])
        at[e[5]]["debit"] += amt
        at[e[6]]["credit"] += amt
    tb = []
    for acc in sorted(at.keys()):
        t = at[acc]
        tb.append({"account":acc,"debit":fmt(t["debit"]),"credit":fmt(t["credit"]),"balance":fmt(t["debit"]-t["credit"])})
    inc = sum(float(t["credit"])-float(t["debit"]) for t in tb if t["account"].startswith("3"))
    exps = sum(float(t["debit"])-float(t["credit"]) for t in tb if t["account"].startswith("4"))
    cl = {"year":config["year"],"income":round2(inc),"expenses":round2(exps),"result":round2(inc-exps),"balances":{"1000":next((float(t["balance"]) for t in tb if t["account"]=="1000"),0.0),"1020":next((float(t["balance"]) for t in tb if t["account"]=="1020"),0.0),"1100":next((float(t["balance"]) for t in tb if t["account"]=="1100"),0.0),"2000":next((float(t["balance"]) for t in tb if t["account"]=="2000"),0.0),"2100":next((float(t["balance"]) for t in tb if t["account"]=="2100"),0.0)}}
    return je, tb, cl

def process_events(events, registrations, members, year, today):
    ep, es, ei = [], [], []
    for ev in events:
        eid = ev["event_id"]; nm = ev["name"]; ed = parse_date(ev["date"])
        cap = int(ev["capacity"]); fm = float(ev["fee_member"]); fg = float(ev["fee_guest"])
        er = [r for r in registrations if r["event_id"]==eid]
        er.sort(key=lambda r:(r.get("registered_at",""),r.get("reg_id","")))
        places = 0; wl = []; rs = {}
        for reg in er:
            rid = reg["reg_id"]; ca = reg.get("cancelled_at",""); mid = reg.get("member_id","")
            if ca and ca.strip():
                cd = parse_datetime(ca)
                cdate = cd.date() if cd else None
                if cdate and cdate <= today:
                    if rid in rs and rs[rid][0]=="place":
                        places -= 1
                        if wl:
                            wr = wl.pop(0); rs[wr] = ("place",rs[wr][1]); places += 1
                    rs[rid] = ("cancelled", rs.get(rid,("waitlist",0.0))[1])
                else:
                    rs[rid] = ("cancelled_late", rs.get(rid,("waitlist",0.0))[1])
            else:
                if places < cap: rs[rid] = ("place",0.0); places += 1
                else: wl.append(rid); rs[rid] = ("waitlist",0.0)
        pt = 0; im = 0.0; ig = 0.0
        for reg in er:
            rid = reg["reg_id"]; status,_ = rs.get(rid,("waitlist",0.0))
            mid = reg.get("member_id",""); gn = reg.get("guest_name",""); gbd = reg.get("guest_birth_date","")
            cf = 0.0
            if ed and ed <= today and status in ("place","cancelled_late"):
                if mid and mid in members:
                    m = members[mid]
                    if m.get("status")=="honorary": cf = 0.0
                    else:
                        bd = parse_date(m.get("birth_date",""))
                        if bd:
                            by = date(ed.year,bd.month,bd.day)
                            age = ed.year-bd.year if ed>=by else ed.year-bd.year-1
                            cf = 0.0 if age<12 else fm
                        else: cf = fm
                elif not mid:
                    gb = parse_date(gbd) if gbd else None
                    if gb:
                        by = date(ed.year,gb.month,gb.day)
                        age = ed.year-gb.year if ed>=by else ed.year-gb.year-1
                        cf = 0.0 if age<12 else fg
                    else: cf = fg
            rs[rid] = (status, cf)
            if status == "place": pt += 1
            if mid: im += cf
            else: ig += cf
            if cf > 0 and mid: ei.append({"member_id":mid,"year":year,"kind":"event","date":ed,"amount":cf,"amount_open":cf,"event_id":eid})
            ep.append({"event_id":eid,"reg_id":rid,"member_id":mid,"guest_name":gn,"status":status,"fee":fmt(cf)})
        es.append({"event_id":eid,"name":nm,"date":ed.isoformat() if ed else "","capacity":cap,"places_taken":pt,"waitlist":len(wl),"income_members":fmt(im),"income_guests":fmt(ig)})
    return ep, es, ei

def generate_report(members, fees, open_items, trial_balance, config, year, today):
    mbc = defaultdict(int); ji = 0; li = 0
    for mid,m in members.items():
        le = parse_date(m.get("left","")); jo = parse_date(m.get("joined",""))
        if not le or le > today: mbc[fee_class(m, today)] += 1
        if jo and jo.year == year: ji += 1
        if le and le.year == year: li += 1
    ibm = defaultdict(list)
    for item in open_items: ibm[item["member_id"]].append(item)
    ot = 0.0; opy = 0.0
    for mid, items in ibm.items():
        for item in items:
            if item["amount_open"] > 0:
                ot += item["amount_open"]
                if item["year"] < year: opy += item["amount_open"]
    evi = 0.0
    for tb in trial_balance:
        if tb["account"]=="3200": evi = float(tb["credit"])-float(tb["debit"]); break
    ua = 0.0
    for tb in trial_balance:
        if tb["account"]=="2100": ua = float(tb["credit"])-float(tb["debit"]); break
    return {"year":year,"members_total":sum(mbc.values()),"members_by_class":{"adult":mbc.get("adult",0),"youth":mbc.get("youth",0),"student":mbc.get("student",0),"pensioner":mbc.get("pensioner",0),"honorary":mbc.get("honorary",0)},"joined_in_year":ji,"left_in_year":li,"fees_billed":round2(sum(fee["fee"] for fee in fees)),"fees_collected":0.0,"open_total":round2(ot),"open_previous_years":round2(opy),"event_income":round2(evi),"unassigned_receipts":round2(ua)}

def process_privacy(privacy_requests, members, audit_lines, fees, allocs, open_items, reminders, event_participants, registrations, year):
    sr = sorted(privacy_requests, key=lambda r:(r.get("date",""),r.get("request_id","")))
    pl, pf = [], []
    for req in sr:
        rid = req["request_id"]; rd = parse_date(req.get("date",""))
        mid = req.get("member_id",""); rt = req.get("type","")
        if mid not in members:
            pl.append({"request_id":rid,"date":req.get("date",""),"member_id":mid,"type":rt,"result":"unknown_member"}); continue
        m = members[mid]
        if rt == "delete":
            le = parse_date(m.get("left",""))
            if not le or le > rd:
                pl.append({"request_id":rid,"date":req.get("date",""),"member_id":mid,"type":rt,"result":"refused_member_active"}); continue
            mi = [i for i in open_items if i["member_id"]==mid]
            if any(i["amount_open"]>0 for i in mi):
                pl.append({"request_id":rid,"date":req.get("date",""),"member_id":mid,"type":rt,"result":"refused_open_items"}); continue
            pl.append({"request_id":rid,"date":req.get("date",""),"member_id":mid,"type":rt,"result":"deleted"}); pf.append(("deleted",mid))
        elif rt == "access":
            pl.append({"request_id":rid,"date":req.get("date",""),"member_id":mid,"type":rt,"result":"done"}); pf.append(("access",mid,m))
    return pl, pf

def write_all_outputs(output_dir, members, rejected_changes, audit_lines, duplicates, fees, open_items, unmatched, allocs, credits_used, returns_list, reminders, rem_items, letters, journal, trial_balance, closing, collections, p008, event_participants, events_summary, report, privacy_log, privacy_files, deleted_members, config, year, today):
    mo = []
    for mid in sorted(members.keys()):
        m = dict(members[mid])
        if mid in deleted_members: m.update({"first_name":"deleted","last_name":"","street":"","zip":"","city":"","email":"","iban":""})
        mo.append(m)
    write_csv_file(os.path.join(output_dir,"members_current.csv"), mo, ["member_id","first_name","last_name","birth_date","street","zip","city","email","iban","family_id","status","joined","left"])
    write_csv_file(os.path.join(output_dir,"duplicates.csv"), [{"member_id_a":d["member_id_a"],"member_id_b":d["member_id_b"],"reason":d["reason"]} for d in duplicates], ["member_id_a","member_id_b","reason"])
    write_csv_file(os.path.join(output_dir,"rejected_changes.csv"), [{"change_id":r["change_id"],"member_id":r["member_id"],"field":r["field"],"reason":r["reason"]} for r in rejected_changes], ["change_id","member_id","field","reason"])
    write_csv_file(os.path.join(output_dir,"audit.csv"), [{"date":a["date"],"change_id":a["change_id"],"member_id":a["member_id"],"field":a["field"],"old_value":a["old_value"],"new_value":a["new_value"]} for a in audit_lines], ["date","change_id","member_id","field","old_value","new_value"])
    fo = [{"member_id":f["member_id"],"year":f["year"],"class_h1":f["class_h1"],"class_h2":f["class_h2"],"fee_h1":fmt(f["fee_h1"]),"fee_h2":fmt(f["fee_h2"]),"discount":fmt(f["discount"]),"family_reduction":fmt(f["family_reduction"]),"fee":fmt(f["fee"])} for f in fees]
    write_csv_file(os.path.join(output_dir,"fees.csv"), fo, ["member_id","year","class_h1","class_h2","fee_h1","fee_h2","discount","family_reduction","fee"])
    write_csv_file(os.path.join(output_dir,"allocations.csv"), [{"member_id":a["member_id"],"year":a["year"],"kind":a["kind"],"date":a["date"].isoformat() if isinstance(a["date"],date) else str(a["date"]),"amount":fmt(a["amount"]),"booking_id":a.get("booking_id","")} for a in allocs], ["member_id","year","kind","date","amount","booking_id"])
    write_csv_file(os.path.join(output_dir,"unmatched.csv"), [{"booking_id":u["booking_id"],"date":u["date"].isoformat() if isinstance(u["date"],date) else str(u["date"]),"amount":fmt(u["amount"]),"sender":u["sender"],"sender_iban":u["sender_iban"],"reference":u["reference"]} for u in unmatched], ["booking_id","date","amount","sender","sender_iban","reference"])
    write_csv_file(os.path.join(output_dir,"credits.csv"), [{"member_id":c["member_id"],"amount":fmt(c["amount"])} for c in credits_used], ["member_id","amount"])
    ibm = defaultdict(list)
    for item in open_items: ibm[item["member_id"]].append(item)
    owed = [{"member_id":mid,"amount":fmt(sum(i["amount_open"] for i in ibm[mid] if i["amount_open"]>0))} for mid in sorted(ibm.keys()) if sum(i["amount_open"] for i in ibm[mid] if i["amount_open"]>0)>0]
    write_csv_file(os.path.join(output_dir,"owed.csv"), owed, ["member_id","amount"])
    io = []
    for item in open_items:
        if item["amount_open"] > 0: io.append({"member_id":item["member_id"],"year":item["year"],"kind":item["kind"],"date":item["date"].isoformat() if isinstance(item["date"],date) else str(item["date"]),"amount_original":fmt(item["amount"]),"amount_open":fmt(item["amount_open"])})
    io.sort(key=lambda x:(x["member_id"],x["year"],item_kind_order(x["kind"]),x["date"]))
    write_csv_file(os.path.join(output_dir,"open_items.csv"), io, ["member_id","year","kind","date","amount_original","amount_open"])
    write_csv_file(os.path.join(output_dir,"reminders.csv"), reminders, ["member_id","year","level","open_amount","fee"])
    ld = os.path.join(output_dir,"letters"); os.makedirs(ld, exist_ok=True)
    for mid, lt in letters: write_text_file(os.path.join(ld, mid+".txt"), lt)
    write_csv_file(os.path.join(output_dir,"journal.csv"), [{"entry_id":e[3],"date":e[4].isoformat() if isinstance(e[4],date) else str(e[4]),"debit":e[5],"credit":e[6],"amount":e[7],"text":e[8]} for e in journal], ["entry_id","date","debit","credit","amount","text"])
    write_csv_file(os.path.join(output_dir,"trial_balance.csv"), trial_balance, ["account","debit","credit","balance"])
    write_json_file(os.path.join(output_dir,"closing.json"), closing)
    if p008: write_pain008(os.path.join(output_dir,"pain008.xml"), p008, config)
    write_csv_file(os.path.join(output_dir,"collections.csv"), collections, ["mandate_id","member_id","sequence","amount"])
    write_csv_file(os.path.join(output_dir,"event_participants.csv"), event_participants, ["event_id","reg_id","member_id","guest_name","status","fee"])
    write_csv_file(os.path.join(output_dir,"events_summary.csv"), events_summary, ["event_id","name","date","capacity","places_taken","waitlist","income_members","income_guests"])
    write_json_file(os.path.join(output_dir,"report.json"), report)
    write_csv_file(os.path.join(output_dir,"privacy_log.csv"), privacy_log, ["request_id","date","member_id","type","result"])
    pd2 = os.path.join(output_dir,"privacy"); os.makedirs(pd2, exist_ok=True)
    for pf in privacy_files:
        if pf[0] == "access": write_privacy_access(os.path.join(pd2, pf[1]+".json"), pf[2], audit_lines, fees, allocs, open_items, reminders, event_participants)

def write_pain008(filepath, txs, config):
    year = config["year"]; today = config["today"]; cd = config["collection_date"]; cr = config["creditor"]
    pns = "urn:iso:std:iso:20022:tech:xsd:pain.008.001.08"
    root = ET.Element("Document", xmlns=pns)
    gh = ET.SubElement(root, "GrpHdr")
    ET.SubElement(gh, "MsgId").text = "DD-"+str(year)+"-"+cd
    ET.SubElement(gh, "CreDtTm").text = today+"T00:00:00"
    ft = [t for t in txs if t["seq_type"]=="FRST"]; rc = [t for t in txs if t["seq_type"]=="RCUR"]
    ET.SubElement(gh, "NbOfTxs").text = str(len(txs))
    ET.SubElement(gh, "CtrlSum").text = "{:.2f}".format(sum(t["amount"] for t in txs))
    for st, gt in [("FRST",ft),("RCUR",rc)]:
        if not gt: continue
        pi = ET.SubElement(root, "PmtInf")
        ET.SubElement(pi, "PmtInfId").text = "DD-"+st+"-"+str(year)
        ET.SubElement(pi, "PmtMtd").text = "DD"
        ET.SubElement(pi, "NbOfTxs").text = str(len(gt))
        ET.SubElement(pi, "CtrlSum").text = "{:.2f}".format(sum(t["amount"] for t in gt))
        ET.SubElement(pi, "ReqdColltnDt").text = cd
        ET.SubElement(pi, "CdtrNm").text = cr["name"]
        ET.SubElement(pi, "CdtrAcct").text = cr["iban"]
        ET.SubElement(pi, "SeqTp").text = st
        for tx in gt:
            te = ET.SubElement(pi, "DrctDbtTxInf")
            ET.SubElement(te, "InstdAmt", Ccy="CHF").text = "{:.2f}".format(tx["amount"])
            ET.SubElement(te, "MndtId").text = tx["mandate_id"]
            ET.SubElement(te, "DtOfSgntr").text = tx.get("signed", today)
            ET.SubElement(te, "EndToEndId").text = tx["member_id"]+"-"+str(year)
            dbtr = ET.SubElement(te, "Dbtr")
            ET.SubElement(dbtr, "Nm").text = tx["first_name"]+" "+tx["last_name"]
            da = ET.SubElement(te, "DbtrAgt")
            ET.SubElement(da, "FinInstnId").text = ""
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(filepath, encoding="unicode", xml_declaration=True)

def write_privacy_access(filepath, member, audit_lines, fees, allocs, open_items, reminders, event_participants):
    mc = [a for a in audit_lines if a["member_id"]==member["member_id"]]
    mf = [f for f in fees if f["member_id"]==member["member_id"]]
    ma = [a for a in allocs if a["member_id"]==member["member_id"]]
    mi = [i for i in open_items if i["member_id"]==member["member_id"]]
    mr = [r for r in reminders if r["member_id"]==member["member_id"]]
    me = [e for e in event_participants if e["member_id"]==member["member_id"]]
    priv = {"member":{k:str(v) for k,v in member.items()},"changes":[{"date":a["date"],"change_id":a["change_id"],"member_id":a["member_id"],"field":a["field"],"old_value":a["old_value"],"new_value":a["new_value"]} for a in mc],"fees":[{"member_id":f["member_id"],"year":f["year"],"class_h1":f["class_h1"],"class_h2":f["class_h2"],"fee_h1":str(f["fee_h1"]),"fee_h2":str(f["fee_h2"]),"discount":str(f["discount"]),"family_reduction":str(f["family_reduction"]),"fee":str(f["fee"])} for f in mf],"allocations":[{"member_id":a["member_id"],"year":a["year"],"kind":a["kind"],"date":str(a["date"]),"amount":str(a["amount"]),"booking_id":a.get("booking_id","")} for a in ma],"open_items":[{"member_id":i["member_id"],"year":i["year"],"kind":i["kind"],"date":str(i["date"]),"amount_original":str(i["amount"]),"amount_open":str(i["amount_open"])} for i in mi],"reminders":[{"member_id":r["member_id"],"year":r["year"],"level":r["level"],"open_amount":r["open_amount"],"fee":r["fee"]} for r in mr],"events":[{"event_id":e["event_id"],"reg_id":e["reg_id"],"member_id":e["member_id"],"guest_name":e.get("guest_name",""),"status":e["status"],"fee":e["fee"]} for e in me]}
    write_json_file(filepath, priv)

def serve_mode(output_dir, port):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/health":
                self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(json.dumps({"status":"ok"}).encode())
            elif self.path.startswith("/members/"):
                mid = self.path.split("/")[-1]
                mp = os.path.join(output_dir,"members_current.csv")
                if os.path.exists(mp):
                    rows = read_csv_file(mp)
                    for r in rows:
                        if r["member_id"]==mid:
                            op = os.path.join(output_dir,"owed.csv"); owed = 0.0
                            if os.path.exists(op):
                                for o in read_csv_file(op):
                                    if o["member_id"]==mid: owed = float(o["amount"]); break
                            r["owed"] = owed
                            self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(json.dumps(r).encode()); return
                self.send_response(404); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(json.dumps({"error":"not found"}).encode())
            elif self.path == "/open_items":
                op = os.path.join(output_dir,"open_items.csv")
                if os.path.exists(op):
                    self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(json.dumps(read_csv_file(op)).encode())
                else: self.send_response(404); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(json.dumps({"error":"not found"}).encode())
            elif self.path == "/report":
                rp = os.path.join(output_dir,"report.json")
                if os.path.exists(rp):
                    with open(rp,"r") as f: report = json.load(f)
                    self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(json.dumps(report).encode())
                else: self.send_response(404); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(json.dumps({"error":"not found"}).encode())
            else:
                self.send_response(404); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(json.dumps({"error":"not found"}).encode())
        def log_message(self, fmt, *args): pass
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()

def batch_run(input_dir, output_dir):
    config = load_config(input_dir)
    year = config["year"]; today = parse_date(config["today"])
    members_raw = read_csv_file(os.path.join(input_dir,"members.csv"))
    member_changes = read_csv_file(os.path.join(input_dir,"member_changes.csv"))
    open_items_prev = read_csv_file(os.path.join(input_dir,"open_items_prev.csv"))
    credits_prev = read_csv_file(os.path.join(input_dir,"credits_prev.csv"))
    discounts = read_csv_file(os.path.join(input_dir,"discounts.csv"))
    expenses = read_csv_file(os.path.join(input_dir,"expenses.csv"))
    opening_balances = read_csv_file(os.path.join(input_dir,"opening_balances.csv"))
    reminders_prev = read_csv_file(os.path.join(input_dir,"reminders_prev.csv"))
    reminder_blocks = read_csv_file(os.path.join(input_dir,"reminder_blocks.csv"))
    mandates = read_csv_file(os.path.join(input_dir,"mandates.csv"))
    collections_prev = read_csv_file(os.path.join(input_dir,"collections_prev.csv"))
    events = read_csv_file(os.path.join(input_dir,"events.csv"))
    registrations = read_csv_file(os.path.join(input_dir,"registrations.csv"))
    privacy_requests = read_csv_file(os.path.join(input_dir,"privacy_requests.csv"))
    members, rejected_changes, audit_lines = apply_member_changes(members_raw, member_changes, today)
    fees, duplicates = compute_fees(members, config, discounts, year)
    open_items = create_open_items(open_items_prev, fees, year)
    all_bl, unmatched, allocs, credits_used, returns_list = process_bank_lines(input_dir, members, open_items, config, year, today)
    apply_credits(open_items, credits_prev, year)
    reminders, rem_items, letters = process_reminders(members, open_items, config, reminders_prev, reminder_blocks, mandates, year, today)
    collections, p008 = process_direct_debit(members, mandates, collections_prev, open_items, config, year, today, returns_list)
    journal, trial_balance, closing = process_bookkeeping(members, open_items, config, fees, expenses, opening_balances, unmatched, allocs, credits_used, returns_list, rem_items, allocs)
    event_participants, events_summary, event_items = process_events(events, registrations, members, year, today)
    for ei in event_items: open_items.append(ei)
    report = generate_report(members, fees, open_items, trial_balance, config, year, today)
    privacy_log, privacy_files = process_privacy(privacy_requests, members, audit_lines, fees, allocs, open_items, reminders, event_participants, registrations, year)
    deleted_members = set()
    for pf in privacy_files:
        if pf[0]=="deleted": deleted_members.add(pf[1])
    write_all_outputs(output_dir, members, rejected_changes, audit_lines, duplicates, fees, open_items, unmatched, allocs, credits_used, returns_list, reminders, rem_items, letters, journal, trial_balance, closing, collections, p008, event_participants, events_summary, report, privacy_log, privacy_files, deleted_members, config, year, today)

if __name__ == "__main__":
    main()
