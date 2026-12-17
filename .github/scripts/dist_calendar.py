#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Χρηματικές διανομές — ΕΠΕΡΧΟΜΕΝΕΣ (§254) — Axion Metrics
==========================================================
Γράφει το assets/divcal.js (window.AXION_DIVCAL) για το block «Χρηματικές διανομές» της
αρχικής: κάθε διανομή εταιρείας της κάλυψης με ημ/νία αποκοπής ή πληρωμής από ΣΗΜΕΡΑ
(ώρα Αθήνας) και μετά. ΔΕΝ αγγίζει το master ούτε το data.js.
§259 (απόφαση user 17/12/2026): μια διανομή βγαίνει από τις επερχόμενες ΜΟΝΟ όταν περάσει στις
πραγματοποιηθείσες (πληρώθηκε ΚΑΙ έχει καταχωρηθεί στο master → home.divk της γέφυρας). Γι' αυτό το
αρχείο κρατά και τις διανομές των τελευταίων KEEP_DAYS ημερών· το φιλτράρισμα το κάνει η αρχική.

Πηγές (όλες Euronext Athens):
  1) Οικονομικό ημερολόγιο (fin-cal-api, κατηγορία «Dividends»): αποκοπή / δικαιούχοι /
     πληρωμή ανά εκδότη και είδος (μέρισμα, προμέρισμα, έκτακτο, επιστροφή κεφαλαίου).
     ΔΕΝ έχει ποσά.
  2) Χρηματικές διανομές (cash-distribution): ποσό €/μτχ — εμφανίζεται ΑΠΟ την αποκοπή.
     Όταν υπάρχει, υπερισχύει.
  3) Ανακοινώσεις του εκδότη (απόφαση user 16/12/2026: «να διαβάζουμε την ανακοίνωση»):
     ποσό ΠΡΙΝ την αποκοπή. Δεκτό ΜΟΝΟ αν (α) το κείμενο αναφέρει την ημ/νία αποκοπής του
     ημερολογίου και (β) το ποσό είναι μονοσήμαντο: ποσό «ανά μετοχή», όχι καθαρό / όχι
     παρακράτηση, όχι κομμάτι μεγαλύτερου αριθμού (σύνολα «18.132.410 ευρώ»)· αν υπάρχει «μικτό»/«μεικτό», αυτό (το τελευταίο — π.χ. προσαυξημένο λόγω ιδίων
     μετοχών). Αλλιώς το ποσό μένει κενό («—» στο site) — ΠΟΤΕ εικασία.

Έξοδος: assets/divcal.js — γράφεται ΜΟΝΟ αν άλλαξε το περιεχόμενο (όχι η σφραγίδα ώρας).
"""
import datetime, html, json, os, re, sys, time, unicodedata, urllib.request

BASE    = "https://athens.euronext.com"
CAL_URL = BASE + "/en/fin-cal-api?date={ym}&page={p}"
ANN_URL = BASE + "/el/market-data/issuers/{cid}/announcements?page={p}"
UA      = {"User-Agent": "AxionMetrics-DivCal/1.0 (+https://axionmetrics.gr)"}
HERE    = os.path.dirname(os.path.abspath(__file__))
ROOT    = os.path.normpath(os.path.join(HERE, "..", ".."))
CIDMAP  = os.path.join(HERE, "euronext_cid_map.json")
OUTJS   = os.path.join(ROOT, "assets", "divcal.js")
MONTHS_AHEAD = 4          # τρέχων μήνας + 3 επόμενοι
MONTHS_BACK  = 2          # §259: και οι 2 προηγούμενοι (αποκοπή τον προηγούμενο μήνα, πληρωμή τώρα)
KEEP_DAYS    = 45         # §259: κρατάμε διανομές με τελευταία ημ/νία έως 45 ημέρες πίσω
ANN_PAGES    = 4          # σελίδες ανακοινώσεων ανά εκδότη (12 γραμμές/σελίδα)
ANN_BACK     = 150        # ημέρες πριν την αποκοπή που ψάχνουμε ανακοίνωση

def log(*a): print(*a, flush=True)

def get(url, tries=4, as_json=False):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                t = r.read().decode("utf-8", "replace")
            return json.loads(t) if as_json else t
        except Exception as e:
            if k == tries - 1: raise
            time.sleep(2 + 3 * k)

def today_athens():
    # Αθήνα = UTC+2 (χειμώνας) / UTC+3 (καλοκαίρι, τελ. Κυριακή Μαρτίου → τελ. Κυριακή Οκτωβρίου)
    now = datetime.datetime.now(datetime.timezone.utc)
    y = now.year
    def last_sun(m):
        d = datetime.datetime(y, m, 31 if m in (3, 10) else 30, 1, tzinfo=datetime.timezone.utc)
        return d - datetime.timedelta(days=(d.weekday() + 1) % 7)
    off = 3 if last_sun(3) <= now < last_sun(10) else 2
    return (now + datetime.timedelta(hours=off)).date()

# ---------------------------------------------------------------- 1) ημερολόγιο
CAT_RE   = re.compile(r'category-calendar">([^<]+)<')
DATE_RE  = re.compile(r'class="date">\s*([0-9.]+)\s*<')
CID_RE   = re.compile(r'/issuers/(\d+)')
TITLE_RE = re.compile(r'title-calendar">([^<]+)<')

def cal_month(ym, max_pages=80):
    """Ίδια σελιδοποίηση με το results_reconciler.py (§32): τέλος = σελίδα ίδια με την προηγούμενη."""
    rows, seen, prev = [], set(), None
    for p in range(max_pages):
        try: js = get(CAL_URL.format(ym=ym, p=p), as_json=True)
        except Exception as e: log("[warn] ημερολόγιο", ym, p, e); break
        items = []
        for blk in (js.get("itemsHtml") or "").split('<div class="item">')[1:]:
            c = CID_RE.search(blk); ca = CAT_RE.search(blk); d = DATE_RE.search(blk); ti = TITLE_RE.search(blk)
            items.append((c.group(1) if c else None, d.group(1).strip() if d else "",
                          ti.group(1).strip() if ti else "", ca.group(1).strip() if ca else ""))
        if not items or items == prev: break
        prev = items
        for it in items:
            if it not in seen: seen.add(it); rows.append(it)
    return rows

def kind_role(title):
    t = title.lower()
    if not any(k in t for k in ("dividend", "divident", "capital return")): return None, None
    kind = ("capital_return" if "capital return" in t else "special" if "special" in t
            else "interim" if "interim" in t else "dividend")
    role = ("ex" if "ex-date" in t else "rec" if "record" in t else "pay" if "payment" in t else None)
    return kind, role

def dmy(s):
    return datetime.date(int(s[6:10]), int(s[3:5]), int(s[:2]))

# ---------------------------------------------------------------- 2) cash-distribution
def cash_amounts():
    """{(symbol, 'YYYY-MM-DD αποκοπή')} → ποσό, από το euronext_monitor (ίδιος parser)."""
    sys.path.insert(0, HERE)
    import euronext_monitor as m
    m.CASH_PAGES = 3
    out = {}
    for r in m.load_distributions():
        try: ex = dmy(r["ex"].replace("/", ".")).isoformat()
        except Exception: continue
        if r.get("price"): out[(r["symbol"], ex)] = r["price"]
    return out

# ---------------------------------------------------------------- 3) ανακοινώσεις
def fold(s):
    s = unicodedata.normalize("NFD", s or "")
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()

MON = ["ιανουαριου", "φεβρουαριου", "μαρτιου", "απριλιου", "μαιου", "ιουνιου",
       "ιουλιου", "αυγουστου", "σεπτεμβριου", "οκτωβριου", "νοεμβριου", "δεκεμβριου"]
ANN_HIT = re.compile(r"μερισμ|διανομ|επιστροφ\w* κεφαλαι|αποκοπ")
ANN_NO  = re.compile(r"παραγραφ|ιδιων μετοχ|επανεπενδυσ")

def mentions_date(ftxt, d):
    """Η ημ/νία αναφέρεται στο κείμενο (21.12.2026 / 21/12/2026 / 21-12-2026 / 21 Δεκεμβρίου 2026 / 21ης ...)."""
    pats = [r"\b0?%d[./-]0?%d[./-](%d|%02d)\b" % (d.day, d.month, d.year, d.year % 100),
            r"\b0?%d\s*(?:η|ης|ην)?\s+%s\s+%d\b" % (d.day, MON[d.month - 1], d.year)]
    return any(re.search(p, ftxt) for p in pats)

# ποσό με ΜΟΝΟ ένα διαχωριστικό δεκαδικών, όχι κομμάτι μεγαλύτερου αριθμού (π.χ. €122.254.074 ή 18.132.410 ευρώ)
NUM = r"(?<![\d.,])(\d{1,3}[,.]\d+)(?![\d]|[.,]\d)"
AMT = re.compile(r"(?:€|ευρω|euro|eur)\s*" + NUM + r"|" + NUM + r"\s*(?:€|ευρω|euro|eur)\b")

def parse_amount(ftxt):
    """→ (ποσό str με κόμμα, αιτιολογία) ή (None, αιτιολογία).
    Πρόταση (clause) = από την προηγούμενη τελεία-κενό ή το προηγούμενο ποσό (έως 250 χαρ. πίσω). Απορρίπτεται
    ποσό όταν η ΤΕΛΕΥΤΑΙΑ λέξη-κλειδί της πρότασης είναι καθαρό / παρακράτηση / φόρος / ονομαστική αξία (και όχι
    μικτό/μεικτό), ή αμέσως μετά ακολουθεί εκατ./χιλ./δισ."""
    cands = []; prev_end = 0
    for m in AMT.finditer(ftxt):
        v = m.group(1) or m.group(2); a, b = m.start(), m.end()
        lo = max(0, a - 250, prev_end); dot = ftxt.rfind(". ", lo, a); prev_end = b
        clause = ftxt[(dot + 2) if dot >= 0 else lo:a]
        after = ftxt[b:b + 60]
        if "ανα μετοχ" not in clause and "ανα μετοχ" not in after: continue
        # η ΤΕΛΕΥΤΑΙΑ λέξη-κλειδί πριν το ποσό αποφασίζει: «…παρακράτηση φόρου…, το οριστικό ΜΕΙΚΤΟ ποσό …» = δεκτό
        neg = max((x.start() for x in re.finditer(r"καθαρ|παρακρατ|φορου|ονομαστικ", clause)), default=-1)
        pos = max((x.start() for x in re.finditer(r"μικτ|μεικτ", clause)), default=-1)
        if neg > pos: continue
        if re.match(r"\s*(?:εκατ|χιλ|δισ|εκ\.)", after): continue
        if re.match(r"\s*(?:ανα μετοχη?)?\s*\(?\s*καθαρ", after): continue   # «€0,22 ανά μετοχή (καθαρό)»
        g = bool(re.search(r"μικτ|μεικτ", clause))
        fin = bool(re.search(r"οριστικ|πλεον|τελικ|αναπροσαρμ", clause))
        cands.append((v.replace(".", ","), g, fin))
    if not cands: return None, "κανένα ποσό «ανά μετοχή»"
    fin = [v for v, g, f in cands if f and g] or [v for v, g, f in cands if f]
    if fin: return fin[-1], "οριστικό"
    mik = [v for v, g, f in cands if g]
    if mik: return mik[-1], "μικτό"
    vals = sorted(set(v for v, g, f in cands), key=lambda x: float(x.replace(",", ".")))
    if len(vals) == 1: return vals[0], "μοναδικό"
    return None, "πολλά ποσά: " + " / ".join(vals)

PDF_RE = re.compile(r'href="(/sites/default/files/hermes[^"]+\.pdf)"', re.I)

def pdf_text(url):
    """Κείμενο του συνημμένου PDF (pdfminer.six). Σε αποτυχία → "" (το ποσό απλώς μένει κενό)."""
    try:
        import io
        from pdfminer.high_level import extract_text
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=60) as r: raw = r.read()
        return extract_text(io.BytesIO(raw)) or ""
    except Exception as e:
        log("[warn] PDF", url, e); return ""

def ann_text(url):
    """Κείμενο ανακοίνωσης = σώμα της σελίδας + τα συνημμένα PDF (οι περισσότεροι εκδότες
    γράφουν «δείτε τη συνημμένη ανακοίνωση» και τα στοιχεία είναι μόνο στο PDF)."""
    t = get(url)
    pdfs = list(dict.fromkeys(PDF_RE.findall(t)))
    t = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", " ", t)
    txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
    end = txt.find("ΘΕΛΕΤΕ ΝΑ ΛΑΜΒΑΝΕΤΕ")
    if end > 0: txt = txt[:end]
    k = txt.rfind("Menu Options")
    txt = txt[k:] if k > 0 else txt
    for h in pdfs[:3]:
        txt += " " + re.sub(r"\s+", " ", pdf_text(BASE + h))
    return txt

def ann_list(cid, since):
    out = []
    for p in range(ANN_PAGES):
        try: t = get(ANN_URL.format(cid=cid, p=p))
        except Exception as e: log("[warn] ανακοινώσεις", cid, p, e); break
        page = []
        for tr in re.findall(r"<tr[^>]*>([\s\S]*?)</tr>", t):
            cells = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip()
                     for c in re.findall(r"<td[^>]*>([\s\S]*?)</td>", tr)]
            dm = next((m for c in cells for m in [re.search(r"(\d{2})-(\d{2})-(\d{4})", c)] if m), None)
            a = re.search(r'href="([^"]+)"', tr)
            if not (cells and dm and a): continue
            d = datetime.date(int(dm.group(3)), int(dm.group(2)), int(dm.group(1)))
            h = a.group(1); h = BASE + h if h.startswith("/") else h
            page.append((d, cells[0], h))
        out += page
        if not page or min(x[0] for x in page) < since: break
    return out

UPD = re.compile(r"επικαιροπ|συμπληρωματ|συμπληρωσ|οριστικ|αναπροσαρμ|ορθη επαναληψη")

def amount_from_announcements(cid, ex, cache):
    """1) ΒΑΣΗ = η νεότερη ανακοίνωση διανομής (έως την αποκοπή) που αναφέρει την ημ/νία αποκοπής.
       2) Νεότερες ενημερώσεις της ίδιας διανομής (από τη βάση ως την αποκοπή, τίτλος/κείμενο
          «επικαιροποίηση / συμπληρωματική / οριστικό / ορθή επανάληψη») υπερισχύουν — εκεί δίνεται
          το ποσό προσαυξημένο λόγω ιδίων μετοχών (ALPHA 11/2026: 0,0552835663 → 0,0556127232,
          EUROBANK 11/2026: 0,05928 → 0,05991· οι ενημερώσεις ΔΕΝ ξαναγράφουν την ημ/νία αποκοπής).
       Ανακοινώσεις ΜΕΤΑ την αποκοπή αγνοούνται."""
    key = (cid, ex.isoformat())
    if key in cache: return cache[key]
    docs = []
    for d, title, url in ann_list(cid, ex - datetime.timedelta(days=ANN_BACK)):
        if d > ex: continue
        ft = fold(title)
        if ANN_NO.search(ft): continue
        generic = ft.strip() in ("ανακοινωση", "announcement")
        if not (ANN_HIT.search(ft) or generic or re.search(r"αποθεματικ", ft)): continue
        try: txt = fold(ann_text(url))
        except Exception as e: log("[warn] ανακοίνωση", url, e); continue
        if not (ANN_HIT.search(txt) or re.search(r"αποθεματικ", txt)): continue
        docs.append((d, ft, txt, url))
    base = next((x for x in docs if mentions_date(x[2], ex)), None)
    if not base:
        cache[key] = (None, "", "δεν βρέθηκε ανακοίνωση με την ημ/νία αποκοπής"); return cache[key]
    vb, whyb = parse_amount(base[2])
    def f(x): return float(x.replace(",", "."))
    for d, ft, txt, url in docs:               # νεότερες πρώτα
        if d <= base[0] or url == base[3]: break
        if not (UPD.search(ft) or UPD.search(txt[:400])): continue
        v, why = parse_amount(txt)
        # ενημέρωση = μικρή διόρθωση της ΙΔΙΑΣ διανομής (ίδιες μετοχές ±3%)· αλλιώς είναι άλλη διανομή
        # (AEM 06/2026: «ενημέρωση» 0,0300332554 έναντι 0,09 της διανομής 22/07 — απορρίπτεται)
        if v and vb and abs(f(v) / f(vb) - 1) <= 0.03:
            cache[key] = (v, url, why + " · ενημέρωση %s" % d.isoformat()); return cache[key]
    cache[key] = (vb, base[3] if vb else "", whyb)
    return cache[key]

# ---------------------------------------------------------------- main
def main():
    td = today_athens()
    cm = json.load(open(CIDMAP, encoding="utf-8"))
    cid2tk = {str(v): k for k, v in cm["by_tk"].items()}
    # §259: ομαδοποίηση ανά (εκδότης, είδος) ΧΡΟΝΙΚΑ — κάθε «ex-date» ανοίγει νέα διανομή, οι
    # «record»/«payment» μπαίνουν στην πιο πρόσφατη διανομή του ίδιου εκδότη/είδους με αποκοπή ≤ αυτών.
    R = {}
    y, mo = td.year, td.month
    for i in range(-MONTHS_BACK, MONTHS_AHEAD):
        k = (mo - 1 + i)
        ym = "%04d-%02d" % (y + k // 12, k % 12 + 1)
        rows = cal_month(ym)
        log("ημερολόγιο", ym, len(rows), "εγγραφές")
        for cid, date, title, cat in rows:
            kind, role = kind_role(title)
            if not kind or not role or cid not in cid2tk: continue
            try: d = dmy(date)
            except Exception: continue
            R.setdefault((cid, kind), set()).add((d, {"ex": 0, "rec": 1, "pay": 2}[role], role))
    groups = []
    for (cid, kind), ev in R.items():
        cur = None
        for d, _o, role in sorted(ev):
            if role == "ex" or cur is None or role in cur:
                cur = {"cid": cid, "tk": cid2tk[cid], "k": kind}; groups.append(cur)
            cur[role] = d
    lim = td - datetime.timedelta(days=KEEP_DAYS)
    items = [g for g in groups if max(g[r] for r in ("ex", "rec", "pay") if r in g) >= lim]
    cash = cash_amounts(); cache = {}
    for g in items:
        g["amt"] = ""; g["src"] = ""; g["url"] = ""
        if g.get("ex") and (g["tk"], g["ex"].isoformat()) in cash:
            g["amt"] = cash[(g["tk"], g["ex"].isoformat())]; g["src"] = "euronext"
        elif g.get("ex"):
            v, url, why = amount_from_announcements(g["cid"], g["ex"], cache)
            if v: g["amt"], g["src"], g["url"] = v, "ann", url
            log("  %-10s %-14s αποκοπή %s → %s (%s)" % (g["tk"], g["k"], g["ex"], v or "—", why))
    # §259: διανομή που κατά το ημερολόγιο ΟΛΟΚΛΗΡΩΘΗΚΕ (όλες οι ημ/νίες πριν από σήμερα) αλλά δεν
    # υπάρχει στις Χρηματικές διανομές του Euronext → ανεπιβεβαίωτη εγγραφή ημερολογίου, δεν κρατιέται.
    def _last(g): return max(g[r] for r in ("ex", "rec", "pay") if r in g)
    for g in items:
        if _last(g) < td and g["src"] != "euronext":
            log("  [εκτός] %-10s %-14s αποκοπή %s πληρωμή %s — ολοκληρωμένη χωρίς εγγραφή στις Χρηματικές διανομές"
                % (g["tk"], g["k"], g.get("ex") or "—", g.get("pay") or "—"))
    items = [g for g in items if not (_last(g) < td and g["src"] != "euronext")]
    items.sort(key=lambda g: (min(x for x in (g.get("ex"), g.get("pay")) if x and x >= td)
                              if any(x and x >= td for x in (g.get("ex"), g.get("pay"))) else td, g["tk"]))
    out = [{"tk": g["tk"], "k": g["k"],
            "ex": g["ex"].isoformat() if g.get("ex") else "",
            "rec": g["rec"].isoformat() if g.get("rec") else "",
            "pay": g["pay"].isoformat() if g.get("pay") else "",
            "amt": g["amt"], "src": g["src"], "url": g["url"]} for g in items]
    payload = {"asof": td.isoformat(), "items": out}
    body = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    old = None
    try:
        t = open(OUTJS, encoding="utf-8").read()
        i = t.index("window.AXION_DIVCAL = ") + len("window.AXION_DIVCAL = ")
        old = json.loads(t[i:t.rindex(";")])
    except Exception: pass
    if old == payload:
        log("καμία αλλαγή —", len(out), "διανομές"); return 0
    open(OUTJS, "w", encoding="utf-8").write(
        "/* Axion Metrics — επερχόμενες χρηματικές διανομές (§254). ΠΑΡΑΓΕΤΑΙ ΑΥΤΟΜΑΤΑ από\n"
        "   .github/scripts/dist_calendar.py (Οικονομικό ημερολόγιο + Χρηματικές διανομές + ανακοινώσεις\n"
        "   Euronext Athens). ΜΗΝ το επεξεργάζεσαι με το χέρι. */\n"
        "window.AXION_DIVCAL = %s;\n" % body)
    log("γράφτηκε", OUTJS, "—", len(out), "διανομές,",
        sum(1 for x in out if x["amt"]), "με ποσό")
    return 0

if __name__ == "__main__":
    sys.exit(main())
