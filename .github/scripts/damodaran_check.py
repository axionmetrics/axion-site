#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
damodaran_check.py — εντοπισμός νέας έκδοσης των δεδομένων του Damodaran για το
μπλοκ «Η Ελλάδα και οι άλλες αγορές» της αρχικής.

ΔΕΝ δημοσιεύει τίποτα. ΔΕΝ γράφει assets/ ούτε master. Μόνο:
  • διαβάζει τη σελίδα datacurrent.html και τα δύο αρχεία που μας ενδιαφέρουν,
  • ελέγχει τη δομή τους,
  • ανοίγει Issue με πίνακα αλλαγών όταν βρει νέα έκδοση (→ email),
  • κρατά μνήμη στο .github/monitor/damodaran_state.json.
Η δημοσίευση γίνεται ΜΟΝΟ μετά από «ΝΑΙ» του user, μέσα στη συνεδρία (βλ. ΕΓΚΡΙΣΗ πιο κάτω).

ΠΗΓΕΣ (ελεγμένο 29/11/2026)
  σελίδα : https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datacurrent.html
           «Data of last full update: January 9, 2026; Country risk premiums last updates: …»
  πολλαπλασιαστές ανά χώρα : .../pc/datasets/countrystats.xls  (ΣΤΑΘΕΡΟ όνομα, μία έκδοση/έτος)
  κίνδυνος χώρας           : λίστα «… update» στη σελίδα· ο Ιανουάριος είναι ctryprem.xlsx
           (ΧΩΡΙΣ ημερομηνία στο όνομα), τα ενδιάμεσα ctrypremApr26.xlsx, ctrypremJuly26.xlsx.
           → ΠΟΤΕ δεν μαντεύουμε όνομα αρχείου· παίρνουμε το link με τη νεότερη ημερομηνία
             από τη λίστα της σελίδας.
  ⚠ Τα αρχεία ΑΝΑΘΕΩΡΟΥΝΤΑΙ σιωπηλά: το ctryprem.xlsx (έκδοση 1/1/2026) έχει Last-Modified
    16/02/2026, το ctrypremJuly26.xlsx 10/07/2026 ενώ η σελίδα γράφει «July 1». Γι' αυτό
    κρατάμε ETag/Last-Modified/sha256 και συγκρίνουμε ΤΙΜΕΣ, όχι μόνο ονόματα.

ΠΑΡΑΘΥΡΑ ΕΛΕΓΧΟΥ (απόφαση user 29/11/2026: «όχι καθημερινός έλεγχος όλο τον χρόνο»)
  full-ΕΕΕΕ    πολλαπλασιαστές : από 1/1 ΚΑΘΕ μέρα μέχρι να βρεθεί η έκδοση του έτους.
               Αν ως 31/1 δεν έχει βγει → ΕΝΑ Issue «καθυστερεί», και ο έλεγχος συνεχίζει.
  crp-ΕΕΕΕ-01  κίνδυνος χώρας Ιανουαρίου : Ιανουάριο–Μάρτιο, μέχρι να βρεθεί.
  crp-ΕΕΕΕ-04  ενδιάμεση Απριλίου : μόνο τον Απρίλιο (μη υποχρεωτική → χωρίς ειδοποίηση αν λείψει).
  crp-ΕΕΕΕ-07  ενδιάμεση Ιουλίου  : μόνο τον Ιούλιο  (το ίδιο).
  Όταν δεν εκκρεμεί τίποτα το script τερματίζει ΠΡΙΝ από οποιαδήποτε σύνδεση.
  Οι μήνες είναι από τις εκδόσεις που φαίνονται στη σελίδα (1/7/2025, 1/1, 1/4, 1/7/2026)·
  ΔΕΝ είναι εγγυημένο πρόγραμμα. Έκδοση εκτός παραθύρου πιάνεται στο επόμενο παράθυρο.

ΑΠΟΤΥΧΙΕΣ
  δίκτυο   : ξαναδοκιμάζει την επόμενη μέρα· Issue μετά από 3 συνεχόμενες αποτυχίες.
  δομή     : (λείπει στήλη/χώρα, μη αριθμητική τιμή, άγνωστη αξιολόγηση) → Issue αμέσως,
             ΜΙΑ φορά ανά διαφορετικό σφάλμα.

ΕΓΚΡΙΣΗ (στη συνεδρία, όχι εδώ)
  Ο user λέει «ΝΑΙ» → τα αρχεία κατεβαίνουν ξανά από τα URL του Issue, ελέγχεται ότι το
  sha256 είναι ΙΔΙΟ με του Issue, μπαίνουν στο DAMODARAN (+ DAMODARAN\\ARCHIVE\\ΕΕΕΕ-ΜΜ\\),
  ενημερώνεται το DAMODARAN\\manifest.json, τρέχει η γέφυρα, και τα νούμερα δείχνονται
  ΠΡΙΝ γραφτούν στη συσκευή.

ΔΟΚΙΜΗ ΧΩΡΙΣ ΔΙΚΤΥΟ
  --fixtures DIR  : το DIR έχει datacurrent.html και τα αρχεία με το όνομα του URL τους.
  --today ΕΕΕΕ-ΜΜ-ΗΗ : υποκατάσταση της σημερινής ημερομηνίας (ώρα Αθήνας).
  --seed          : γράφει αρχική μνήμη από τις ΤΡΕΧΟΥΣΕΣ εκδόσεις, χωρίς Issue.
"""
import argparse, datetime as dt, hashlib, io, json, os, re, sys, urllib.request, urllib.error
from zoneinfo import ZoneInfo

PAGE = 'https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datacurrent.html'
UA   = 'AxionMetricsBot/1.0 (+https://www.axionmetrics.gr)'
FMT  = 1
LABEL = 'damodaran'

# Οι 16 αγορές του μπλοκ (αγγλικό όνομα όπως στα αρχεία → ελληνικό όνομα στο site).
COUNTRIES = [('Greece','Ελλάδα'),('Germany','Γερμανία'),('France','Γαλλία'),('Italy','Ιταλία'),
             ('Spain','Ισπανία'),('Portugal','Πορτογαλία'),('Netherlands','Ολλανδία'),
             ('United Kingdom','Ην. Βασίλειο'),('United States','ΗΠΑ'),('Japan','Ιαπωνία'),
             ('Poland','Πολωνία'),('Turkey','Τουρκία'),('China','Κίνα'),('India','Ινδία'),
             ('Brazil','Βραζιλία'),('South Africa','Ν. Αφρική')]
EL = dict(COUNTRIES)

# countrystats: στήλες με ΤΟ ΟΝΟΜΑ τους (όχι με θέση) — αν αλλάξει η σειρά, δουλεύει· αν
# αλλάξει το όνομα, σταματά με Issue αντί να διαβάσει λάθος στήλη.
CS_COLS = {'count':'count', 'mcap':'sum(Market Cap (in US $))', 'pe':'median(Trailing PE)',
           'pb':'median(PBV)', 'ev':'median(EV/EBITDA)', 'dy':'Dividend Yield'}
# Μεγέθη με κατάταξη: (κλειδί, τίτλος, δεκαδικά εμφάνισης, αύξουσα=1η η μικρότερη, %)
METRICS = [('pe','P/E',1,True,False),('pb','P/BV',2,True,False),
           ('ev','EV/EBITDA',1,True,False),('dy','Μερ. απόδοση',1,False,True)]
# ctryprem, φύλλο «ERPs by country»
CP_SHEET = 'ERPs by country'
CP_COLS  = {'moody':"Moody's rating", 'crp':'Country Risk Premium'}
MOODYS = {'Aaa','Aa1','Aa2','Aa3','A1','A2','A3','Baa1','Baa2','Baa3','Ba1','Ba2','Ba3',
          'B1','B2','B3','Caa1','Caa2','Caa3','Ca','C'}
MONTHS = {m:i for i,m in enumerate(['January','February','March','April','May','June','July',
          'August','September','October','November','December'],1)}

class StructureError(Exception): pass

def log(*a): print(*a, flush=True)

# ───────────────────────────────────────────────────────────── δίκτυο / fixtures
FIX = None
def _fixname(url): return url.rstrip('/').split('/')[-1]

def http(url, method='GET', timeout=60):
    """→ (bytes|None, headers dict)."""
    if FIX:
        p = os.path.join(FIX, _fixname(url))
        if not os.path.exists(p): raise urllib.error.URLError('fixture λείπει: '+p)
        raw = open(p,'rb').read()
        h = {'etag':'"fx-'+hashlib.sha256(raw).hexdigest()[:12]+'"','last-modified':'fixture',
             'content-length':str(len(raw))}
        return (None if method=='HEAD' else raw), h
    req = urllib.request.Request(url, method=method, headers={'User-Agent':UA})
    last = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                h = {k.lower():v for k,v in r.headers.items()}
                return (None if method=='HEAD' else r.read()), h
        except urllib.error.HTTPError as e:
            if e.code < 500: raise
            last = e
        except Exception as e:
            last = e
    raise last

# ───────────────────────────────────────────────────────────── GitHub Issue
def issue(title, body):
    tok = os.environ.get('GITHUB_TOKEN'); repo = os.environ.get('GITHUB_REPOSITORY')
    if not tok or not repo:
        log('[issue παραλείπεται — χωρίς GITHUB_TOKEN]', title); log(body); return
    req = urllib.request.Request('https://api.github.com/repos/%s/issues'%repo,
        data=json.dumps({'title':title,'body':body,'labels':[LABEL]}).encode('utf-8'),
        headers={'Authorization':'Bearer '+tok,'Accept':'application/vnd.github+json',
                 'Content-Type':'application/json','User-Agent':UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as r: log('issue:', r.status, title)
    except Exception as e:
        log('issue ΑΠΕΤΥΧΕ:', e); raise   # να φανεί ως αποτυχία του workflow

# ───────────────────────────────────────────────────────────── σελίδα
def parse_page(html):
    m = re.search(r'Data of last full update:.*?([A-Z][a-z]+)\s+(\d{1,2}),\s*(\d{4})', html, re.S)
    if not m or m.group(1) not in MONTHS:
        raise StructureError('Η σελίδα δεν έχει πια τη φράση «Data of last full update: <ημερομηνία>».')
    full = dt.date(int(m.group(3)), MONTHS[m.group(1)], int(m.group(2)))
    crp = []
    for href, lab in re.findall(r'<a[^>]+href="([^"]*ctryprem[^"]*\.xlsx?)"[^>]*>([^<]*)</a>', html, re.I):
        d = re.search(r'([A-Z][a-z]+)\s+(\d{1,2}),\s*(\d{4})\s+update', lab)
        if d and d.group(1) in MONTHS:
            crp.append({'url':href.strip(),'label':' '.join(lab.split()),
                        'date':dt.date(int(d.group(3)),MONTHS[d.group(1)],int(d.group(2))).isoformat()})
    if not crp:
        raise StructureError('Η σελίδα δεν έχει πια λίστα «… update» με αρχεία ctryprem.')
    cs = re.search(r'href="([^"]*/countrystats\.xls[x]?)"', html)
    if not cs:
        raise StructureError('Η σελίδα δεν έχει πια σύνδεσμο προς countrystats.xls.')
    crp.sort(key=lambda x:x['date'], reverse=True)
    return {'full_update':full.isoformat(), 'crp':crp, 'countrystats_url':cs.group(1)}

# ───────────────────────────────────────────────────────────── ανάγνωση αρχείων
def _rows(raw, sheet=None):
    """Όλες οι γραμμές ως λίστες τιμών· .xls (xlrd) ή .xlsx (openpyxl) από τα magic bytes."""
    if raw[:4] == b'PK\x03\x04':
        import openpyxl
        wb = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
        if sheet and sheet not in wb.sheetnames:
            raise StructureError('Λείπει το φύλλο «%s».'%sheet)
        ws = wb[sheet] if sheet else wb.worksheets[0]
        return [list(r) for r in ws.iter_rows(values_only=True)], 'xlsx'
    import xlrd
    b = xlrd.open_workbook(file_contents=raw)
    if sheet and sheet not in b.sheet_names():
        raise StructureError('Λείπει το φύλλο «%s».'%sheet)
    s = b.sheet_by_name(sheet) if sheet else b.sheet_by_index(0)
    return [s.row_values(r) for r in range(s.nrows)], 'xls'

def _date(v, kind):
    if isinstance(v, dt.datetime): return v.date().isoformat()
    if isinstance(v, (int,float)) and v > 30000:         # αριθμός σειράς Excel
        return (dt.date(1899,12,30)+dt.timedelta(days=int(v))).isoformat()
    return None

def _num(v, what):
    if isinstance(v, (int,float)) and not isinstance(v, bool): return float(v)
    raise StructureError('Μη αριθμητική τιμή για %s: %r'%(what, v))

def _header(rows, first, cols, what):
    for i, r in enumerate(rows[:40]):
        if r and str(r[0]).strip() == first:
            hdr = [str(x).strip() if x is not None else '' for x in r]
            idx = {}
            for k, name in cols.items():
                if name not in hdr:
                    raise StructureError('%s: λείπει η στήλη «%s».'%(what, name))
                idx[k] = hdr.index(name)
            return i, idx
    raise StructureError('%s: δεν βρέθηκε γραμμή επικεφαλίδας «%s».'%(what, first))

def read_countrystats(raw):
    rows, _ = _rows(raw)
    date = None
    for r in rows[:5]:
        if r and str(r[0]).strip().lower().startswith('date updated'):
            date = _date(r[1], 'cs')
    h, idx = _header(rows, 'Country', CS_COLS, 'countrystats')
    by = {str(r[0]).strip(): r for r in rows[h+1:] if r and r[0]}
    out = {}
    for en in [c for c,_ in COUNTRIES] + ['Global']:
        if en not in by: raise StructureError('countrystats: λείπει η χώρα «%s».'%en)
        r = by[en]
        out[en] = {k: _num(r[i], '%s/%s'%(en, CS_COLS[k])) for k, i in idx.items()}
        for k in ('pe','pb','ev'):
            if not (0 < out[en][k] < 500): raise StructureError('countrystats: %s %s=%s εκτός λογικών ορίων.'%(en,k,out[en][k]))
        if not (0 <= out[en]['dy'] < 0.5): raise StructureError('countrystats: %s μερισματική=%s εκτός ορίων.'%(en,out[en]['dy']))
    return {'date_in_file':date, 'rows':out}

def read_ctryprem(raw):
    rows, _ = _rows(raw, CP_SHEET)
    date = None
    for r in rows[:6]:
        if r and str(r[0]).strip().lower().startswith('date of update'):
            date = _date(r[1], 'cp')
    h, idx = _header(rows, 'Country', CP_COLS, 'ctryprem')
    by = {str(r[0]).strip(): r for r in rows[h+1:] if r and r[0]}
    out = {}
    for en, _ in COUNTRIES:
        if en not in by: raise StructureError('ctryprem: λείπει η χώρα «%s».'%en)
        r = by[en]; mo = str(r[idx['moody']]).strip()
        if mo not in MOODYS: raise StructureError('ctryprem: %s άγνωστη αξιολόγηση «%s».'%(en, mo))
        crp = _num(r[idx['crp']], en+'/crp')
        if not (0 <= crp < 0.5): raise StructureError('ctryprem: %s κίνδυνος χώρας=%s εκτός ορίων.'%(en,crp))
        out[en] = {'moody':mo, 'crp':crp}
    return {'date_in_file':date, 'rows':out}

# ───────────────────────────────────────────────────────────── εμφάνιση / κατάταξη
def fnum(x, d, pc=False):
    s = ('%.*f' % (d, x*100 if pc else x)).replace('.', ',')
    return s + ('%' if pc else '')

def ranks(rows, key, d, asc, pc):
    """Κατάταξη ανταγωνισμού πάνω στην ΕΜΦΑΝΙΖΟΜΕΝΗ (στρογγυλεμένη) τιμή — όπως στο site."""
    L = sorted([c for c,_ in COUNTRIES], key=lambda c: rows[c][key], reverse=not asc)
    out, prev, pr = {}, None, 0
    for i, c in enumerate(L):
        v = fnum(rows[c][key], d, pc)
        if v != prev: pr, prev = i+1, v
        out[c] = pr
    return out

def report_full(new, old, meta):
    n = new['rows']; o = old['rows'] if old else None
    L = ['Βρέθηκε **νέα έκδοση πολλαπλασιαστών ανά χώρα** (countrystats).', '',
         '| | |', '|---|---|',
         '| Ημερομηνία στη σελίδα | %s |' % meta['page_date'],
         '| Ημερομηνία μέσα στο αρχείο | %s |' % (new['date_in_file'] or '—'),
         '| Αρχείο | %s |' % meta['url'],
         '| Last-Modified | %s |' % meta.get('last_modified','—'),
         '| sha256 | `%s` |' % meta['sha256'], '',
         '### Ελλάδα', '', '| Μέγεθος | Πριν | Τώρα | Θέση πριν | Θέση τώρα | Κόσμος τώρα |',
         '|---|---:|---:|---:|---:|---:|']
    for k, t, d, asc, pc in METRICS:
        rn = ranks(n, k, d, asc, pc)
        ro = ranks(o, k, d, asc, pc) if o else {}
        L.append('| %s | %s | %s | %s | %s | %s |' % (t,
            fnum(o['Greece'][k], d, pc) if o else '—', fnum(n['Greece'][k], d, pc),
            ('%dη' % ro['Greece']) if o else '—', '%dη' % rn['Greece'], fnum(n['Global'][k], d, pc)))
    L += ['', '### Όλες οι αγορές (τώρα · θέση)', '',
          '| Αγορά | ' + ' | '.join(t for _,t,_,_,_ in METRICS) + ' |',
          '|---|' + '---:|'*len(METRICS)]
    R = {k: ranks(n, k, d, asc, pc) for k, _, d, asc, pc in METRICS}
    for en, el in COUNTRIES:
        L.append('| %s | ' % el + ' | '.join('%s · %dη' % (fnum(n[en][k], d, pc), R[k][en])
                                             for k, _, d, asc, pc in METRICS) + ' |')
    L.append('| Παγκόσμιος μέσος | ' + ' | '.join(fnum(n['Global'][k], d, pc) for k,_,d,_,pc in METRICS) + ' |')
    return '\n'.join(L)

def report_crp(new, old, meta):
    n = new['rows']; o = old['rows'] if old else None
    L = ['Βρέθηκε **νέα έκδοση κινδύνου χώρας** (%s).' % meta['label'], '',
         '| | |', '|---|---|',
         '| Ημερομηνία μέσα στο αρχείο | %s |' % (new['date_in_file'] or '—'),
         '| Αρχείο | %s |' % meta['url'],
         '| Last-Modified | %s |' % meta.get('last_modified','—'),
         '| sha256 | `%s` |' % meta['sha256'], '',
         '| Αγορά | Moody\'s πριν | Moody\'s τώρα | Κίνδυνος χώρας πριν | Κίνδυνος χώρας τώρα |',
         '|---|---|---|---:|---:|']
    for en, el in COUNTRIES:
        ch = o and (o[en]['moody'] != n[en]['moody'] or fnum(o[en]['crp'],2,True) != fnum(n[en]['crp'],2,True))
        nm = ('**%s**' % el) if (en == 'Greece' or ch) else el
        L.append('| %s | %s | %s | %s | %s |' % (nm, o[en]['moody'] if o else '—', n[en]['moody'],
                 fnum(o[en]['crp'],2,True) if o else '—', fnum(n[en]['crp'],2,True)))
    L += ['', 'Με **έντονα**: η Ελλάδα και όσες αγορές άλλαξαν.']
    return '\n'.join(L)

TAIL = ('\n\n---\nΤίποτα δεν δημοσιεύεται αυτόματα. Για δημοσίευση: «ΝΑΙ» στη συνεδρία του Claude '
        '— κατεβάζει ξανά τα αρχεία, ελέγχει ότι το sha256 είναι ίδιο με το παραπάνω, '
        'ενημερώνει τον φάκελο DAMODARAN και τρέχει τη γέφυρα.\n'
        'Πηγή: Aswath Damodaran, NYU Stern — ' + PAGE)

# ───────────────────────────────────────────────────────────── παράθυρα
def pending(state, today):
    Y, m = today.year, today.month
    f = state.get('found', {}); p = []
    if 'full-%d' % Y not in f: p.append(('full', 'full-%d' % Y, dt.date(Y,1,1)))
    if m <= 3 and 'crp-%d-01' % Y not in f: p.append(('crp', 'crp-%d-01' % Y, dt.date(Y,1,1)))
    for wm in (4, 7):
        if m == wm and 'crp-%d-%02d' % (Y,wm) not in f: p.append(('crp', 'crp-%d-%02d' % (Y,wm), dt.date(Y,wm,1)))
    return p

def fetch_file(url):
    raw, h = http(url)
    return raw, {'url':url, 'etag':h.get('etag'), 'last_modified':h.get('last-modified'),
                 'length':len(raw), 'sha256':hashlib.sha256(raw).hexdigest()}

def same_values(a, b):
    return json.dumps(a['rows'], sort_keys=True) == json.dumps(b['rows'], sort_keys=True)

# ───────────────────────────────────────────────────────────── κύριο
def main():
    global FIX
    ap = argparse.ArgumentParser()
    ap.add_argument('--state', default='.github/monitor/damodaran_state.json')
    ap.add_argument('--fixtures'); ap.add_argument('--today'); ap.add_argument('--seed', action='store_true')
    a = ap.parse_args(); FIX = a.fixtures
    today = dt.date.fromisoformat(a.today) if a.today else dt.datetime.now(ZoneInfo('Europe/Athens')).date()
    state = json.load(open(a.state, encoding='utf-8')) if os.path.exists(a.state) else {'fmt':FMT}
    state.setdefault('found', {}); state.setdefault('flags', {}); state.setdefault('errors', [])

    def save():
        state['fmt'] = FMT
        os.makedirs(os.path.dirname(a.state) or '.', exist_ok=True)
        with open(a.state, 'w', encoding='utf-8') as fh:
            json.dump(state, fh, ensure_ascii=False, indent=1, sort_keys=True); fh.write('\n')

    todo = [] if a.seed else pending(state, today)
    if not a.seed and not todo:
        log('Τίποτα σε εκκρεμότητα για %s — καμία σύνδεση.' % today); return 0
    log('Εκκρεμούν:', ', '.join(k for _,k,_ in todo) or '(seed)')

    try:
        html, _ = http(PAGE); page = parse_page(html.decode('utf-8','replace'))
        state['fail_count'] = 0
    except StructureError as e:
        return structure_fail(state, save, str(e))
    except Exception as e:
        state['fail_count'] = state.get('fail_count', 0) + 1
        log('Αποτυχία σύνδεσης (%d η συνεχόμενη): %s' % (state['fail_count'], e))
        if state['fail_count'] == 3:
            issue('Damodaran: 3 συνεχόμενες αποτυχίες σύνδεσης',
                  'Ο έλεγχος δεν μπορεί να διαβάσει τη σελίδα %s εδώ και 3 εκτελέσεις.\n\nΤελευταίο σφάλμα: `%s`\n\n'
                  'Ο έλεγχος συνεχίζει κάθε μέρα μέσα στο παράθυρο.' % (PAGE, e))
        save(); return 0

    state['last_check'] = today.isoformat()
    full_date = dt.date.fromisoformat(page['full_update'])
    newest = page['crp'][0]
    try:
        # ── SEED: αρχική μνήμη από τις τρέχουσες εκδόσεις, χωρίς Issue
        if a.seed:
            raw, meta = fetch_file(page['countrystats_url']); cs = read_countrystats(raw)
            meta['page_date'] = page['full_update']
            state['files'] = {'countrystats': meta}; state['extract'] = {'countrystats': cs}
            raw, meta = fetch_file(newest['url']); cp = read_ctryprem(raw)
            meta['label'] = newest['label']; meta['page_date'] = newest['date']
            state['files']['ctryprem'] = meta; state['extract']['ctryprem'] = cp
            state['found']['full-%d' % full_date.year] = page['full_update']
            nd = dt.date.fromisoformat(newest['date'])
            for wm in (1, 4, 7):
                if nd >= dt.date(nd.year, wm, 1): state['found']['crp-%d-%02d' % (nd.year, wm)] = newest['date']
            save(); log('Seed OK:', json.dumps(state['found'])); return 0

        old = state.get('extract', {}); files = state.setdefault('files', {})
        # ── πολλαπλασιαστές
        if any(k == 'full' for k,_,_ in todo):
            key = 'full-%d' % today.year
            if full_date.year == today.year:
                raw, meta = fetch_file(page['countrystats_url']); cs = read_countrystats(raw)
                meta['page_date'] = page['full_update']
                if old.get('countrystats') and same_values(cs, old['countrystats']):
                    log('Η σελίδα γράφει %s αλλά οι τιμές των 16 αγορών είναι ίδιες — αναμονή.' % page['full_update'])
                else:
                    issue('Damodaran: νέοι πολλαπλασιαστές ανά χώρα (%s)' % page['full_update'],
                          report_full(cs, old.get('countrystats'), meta) + TAIL)
                    files['countrystats'] = meta; old['countrystats'] = cs
                    state['found'][key] = page['full_update']
            else:
                log('Πολλαπλασιαστές: τελευταία πλήρης ανανέωση %s — όχι ακόμη του %d.' % (page['full_update'], today.year))
                flag = 'late-%d' % today.year
                if today >= dt.date(today.year, 2, 1) and not state['flags'].get(flag):
                    issue('Damodaran: καθυστερεί η ετήσια έκδοση %d' % today.year,
                          'Ως τις %s η σελίδα γράφει ακόμη «Data of last full update: %s».\n\n'
                          'Ο έλεγχος συνεχίζει κάθε μέρα μέχρι να βρεθεί. Το μπλοκ της αρχικής δείχνει '
                          'ακόμη τα δεδομένα με την ημερομηνία τους.' % (today.strftime('%d/%m/%Y'), page['full_update']))
                    state['flags'][flag] = True
        # ── κίνδυνος χώρας
        for kind, key, start in todo:
            if kind != 'crp' or key in state['found']: continue
            nd = dt.date.fromisoformat(newest['date'])
            if nd < start:
                log('Κίνδυνος χώρας: νεότερη έκδοση %s — καμία νέα για %s.' % (newest['label'], key)); continue
            prev = files.get('ctryprem', {})
            if prev.get('url') == newest['url'] and prev.get('page_date') == newest['date']:
                state['found'][key] = newest['date']; continue      # ήδη γνωστή (π.χ. από seed)
            raw, meta = fetch_file(newest['url']); cp = read_ctryprem(raw)
            meta['label'] = newest['label']; meta['page_date'] = newest['date']
            if old.get('ctryprem') and same_values(cp, old['ctryprem']):
                log('Νέα έκδοση %s με ΙΔΙΕΣ τιμές για τις 16 αγορές — χωρίς Issue.' % newest['label'])
            else:
                issue('Damodaran: νέος κίνδυνος χώρας (%s)' % newest['label'],
                      report_crp(cp, old.get('ctryprem'), meta) + TAIL)
                old['ctryprem'] = cp
            files['ctryprem'] = meta; state['found'][key] = newest['date']
        # ── σιωπηλή αναθεώρηση των αρχείων που ήδη έχουμε (π.χ. ctryprem.xlsx 16/02/2026)
        for name, reader, rep in (('countrystats', read_countrystats, report_full), ('ctryprem', read_ctryprem, report_crp)):
            f = files.get(name)
            if not f: continue
            _, h = http(f['url'], 'HEAD')
            if h.get('etag') and h.get('etag') == f.get('etag'): continue
            raw, meta = fetch_file(f['url'])
            if meta['sha256'] == f.get('sha256'): f['etag'] = meta['etag']; continue
            new = reader(raw); meta.update({k:f[k] for k in ('label','page_date') if k in f})
            if old.get(name) and same_values(new, old[name]):
                log('%s: αναθεώρηση αρχείου χωρίς αλλαγή στις 16 αγορές.' % name)
            else:
                issue('Damodaran: ΑΝΑΘΕΩΡΗΘΗΚΕ το %s' % f['url'].split('/')[-1],
                      'Το αρχείο άλλαξε χωρίς νέα ημερομηνία στη σελίδα και άλλαξαν τιμές των αγορών μας.\n\n'
                      + rep(new, old.get(name), meta) + TAIL)
                old[name] = new
            files[name] = meta
        state['extract'] = old
    except StructureError as e:
        return structure_fail(state, save, str(e))
    save(); return 0

def structure_fail(state, save, msg):
    log('ΣΦΑΛΜΑ ΔΟΜΗΣ:', msg)
    sig = hashlib.sha256(msg.encode()).hexdigest()[:12]
    if sig not in state['errors']:
        issue('Damodaran: άλλαξε η δομή της πηγής',
              '%s\n\nΤίποτα δεν διαβάστηκε. Χρειάζεται προσαρμογή του `.github/scripts/damodaran_check.py`.\n\nΣελίδα: %s' % (msg, PAGE))
        state['errors'].append(sig)
    # exit 0: η ειδοποίηση είναι το Issue (μία φορά ανά σφάλμα). Με exit 1 το GitHub θα έστελνε
    # και email «Run failed» σε ΚΑΘΕ εκτέλεση μέχρι να διορθωθεί το script.
    save(); return 0

if __name__ == '__main__':
    sys.exit(main())
