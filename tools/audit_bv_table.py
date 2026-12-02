"""Check Data/bvs_parameters.json against its sources.

    python tools/audit_bv_table.py PATH/TO/bvparm2020.cif [PATH/TO/yc5011sup1.txt]
        [--gagne2021 PATH/TO/table1.csv]

The second file is the text of Chen and Adams (2017), IUCrJ 4, 614,
supporting information (pdftotext -layout yc5011sup1.pdf). With it, every
entry from their softNC1 set is checked against Table S1, and so is the rule
that adds them: a softNC1 pair fitted to at least three environments goes in
where Brown and Gagne have no published row at the anion charge Eir uses,
and no other softNC1 pair does.

From 2.0.51 (#77), Gagne (2021), Chem. Sci. 12, 4599, Table 1, gives N(3-)
pairs (reference 'Gagne2021') by the rule NRM set on 2 Dec 2026: his fit
replaces any other entry where it rests on at least 10 nitride polyhedra,
and fills a pair nothing else gives where it rests on at least 3. Each such
entry records how he fitted it ('gagne2021_fit': refined, or one of his
three constrained routes, Table 1, note c) and his sample ('n_polyhedra').
With --gagne2021, a CSV of Table 1 (columns ion, n_polyhedra, r0, b, method;
method blank for a refined fit, else his note c number), the entries are
checked against it and the rule is checked both ways. Without it, the
Gagne2021 entries are checked for form only.

Brown's bvparm2020.cif is not part of this repository; it is distributed by
the IUCr (https://www.iucr.org/resources/data/datasets/bond-valence-parameters).
Every entry in the table must match a row of it: same cation, valence and
anion, the anion charge the entry records, its R0 and b, and the reference
code the entry records ('bs' is Gagne and Hawthorne, 2015). The entries
taken from elsewhere are listed in NOT_IN_BROWN_2020 with their values:
Fe4+-O from Brown (2009), Table 2, and Np4+-O from Gilson and Burns (2021),
Coord. Chem. Rev. 445, 213994, section 2.3.

One row of Brown's file is read differently, as BROWN_CORRECTIONS records:
his second Pm3+-Cl row from Zachariasen (1978), R0 2.82, is Pm3+-I (#85).

Brese and O'Keeffe's (1991) rows that Brown lists with the cation's valence
unstated (valence 9 in the file, code 'b') are used, from 2.0.50 (#13), only
for an element with one valence, both in Data/common_oxidation_states.json and
in Gagne's bond length surveys (Data/gagne_bond_lengths.json), at that
valence, and only where nothing else gives the pair: no Gagne and Hawthorne
(2015) parameters, no row of Brown's at a stated valence, no Chen and Adams
fit, and no entry removed on purpose (bvs_parameters_excluded.json). Such an entry records
'valence_in_source': 'unstated'. Every row that qualifies must be in the
table.

Each entry must also be the row the merge rule picks: Gagne (2021) for
N(3-), by the rule above, and Gagne and Hawthorne (2015) for O(2-) first, then Brown and Altermatt (1985, 'a'), then Brese and O'Keeffe
(1991, 'b'), then any other published source, then the unpublished ones
(Brown's private communications 'e', Sidey's 'bi', and Hu's 'bq', listed as
'to be published'). Where published rows of equal rank from different
sources differ, the table takes the most recent, unless Brown restricts that
row to a context ('in trans-metal complexes'). Rows of one source that differ
(spin states, two fits in one paper) are reported, not failed.

Exits 1 if any entry fails.
"""
import ast
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / 'Data' / 'bvs_parameters.json'
COMMON = ROOT / 'Data' / 'common_oxidation_states.json'
GAGNE = ROOT / 'Data' / 'gagne_bond_lengths.json'
EXCLUDED = ROOT / 'Data' / 'bvs_parameters_excluded.json'
# the charge Eir gives each anion (ALWAYS_ANION and AMPHOTERIC_ANION, CELL 1)
EIR_ANION = {'O': -2, 'F': -1, 'Cl': -1, 'Br': -1, 'I': -1, 'S': -2, 'Se': -2,
             'Te': -2, 'N': -3, 'P': -3, 'As': -3, 'H': -1, 'C': -4, 'Si': -4,
             'B': -3}
# Rows of Brown's file read differently, with the reason (#85): the second
# Zachariasen (1978) Pm(3+)-Cl row sits where I comes in his F, Cl, Br, I
# order for each lanthanide, and its R0 lies between his Nd(3+)-I (2.84) and
# Sm(3+)-I (2.80). Keyed (cation, valence, anion, anion charge, R0, b, code).
BROWN_CORRECTIONS = {('Pm', 3, 'Cl', -1, 2.82, 0.40, 'p'): 'I'}
NOT_IN_BROWN_2020 = {"('Fe', 4, 'O')": ('Brown_2009_Table2_ref54', 1.78, 0.37),
                     "('Np', 4, 'O')": ('GilsonBurns2021', 2.054, 0.417)}


# Sources Brown lists that are not published: his own private communications
# ('e'), Sidey's (2012, 'bi'), and Hu (2014) 'to be published' ('bq', whose
# nitride rows are given per spin state). They rank last.
UNPUBLISHED = {'e', 'bi', 'bq'}
PSEUDO = {'Nx', 'Hx', 'Nh'}


def rank(code, ref):
    if ref == 'Gagne2015':
        return -1
    return 0 if code == 'a' else 1 if code == 'b' else 3 if code in UNPUBLISHED else 2


def read_softnc1(path):
    """Table S1 rows: {(M, vM, X): (vX, n, b, R0_softNC1)}."""
    num = r'-?\d+(?:\.\d+)?'
    pat = re.compile(rf'^\s*([A-Z][a-z]?)\s+(-?\d+)\s+([A-Z][a-z]?)\s+(-?\d+)\s+(\d+)\s+'
                     rf'({num})' + rf'\s+({num})' * 11 + r'\s*$')
    out, live = {}, False
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        if 'Table S1' in line:
            live = True
        if 'Table S2' in line:
            live = False
        m = pat.match(line) if live else None
        if m:
            g = m.groups()
            out[(g[0], int(g[1]), g[2])] = (int(g[3]), int(g[4]), float(g[5]), float(g[10]))
    return out


# Fit routes, Table 1 notes a to c and the ESI. Note c gives route 3 as
# 'B fixed to 0.399'; the ESI defines it as B fixed to its mean over all
# families combined, 0.422 A, and every route-3 row has b = 0.422.
G21_FIT = {'': 'refined', '1': 'R0 fixed to its predicted value',
           '2': 'B fixed to its family average', '3': 'B fixed to its mean over all families, 0.422'}


G21_REPLACE, G21_FILL = 10, 3


def read_gagne2021(path):
    """Table 1 rows: {(M, vM, 'N'): (R0, B, fit, n_polyhedra)}."""
    import csv
    out = {}
    for row in csv.DictReader(open(path, encoding='utf-8')):
        m = re.match(r'([A-Z][a-z]?)(\d*)\+$', row['ion'].strip())
        out[(m.group(1), int(m.group(2) or 1), 'N')] = (
            float(row['r0']), float(row['b']), G21_FIT[row['method'].strip()],
            int(row['n_polyhedra']))
    return out


def main(bvparm, softnc1=None, gagne2021=None):
    lines = Path(bvparm).read_text(encoding='latin-1').splitlines()
    start = next(i for i, l in enumerate(lines)
                 if l.strip() == '_valence_param_details') + 1
    rows = defaultdict(list)
    note = {}
    for l in lines[start:]:
        t = l.split()
        if len(t) >= 7 and re.match(r'^-?\d+$', t[1]) and re.match(r'^-?\d+$', t[3]):
            try:
                r = (int(t[3]), float(t[4]), float(t[5]), t[6])
            except ValueError:
                continue
            t[2] = BROWN_CORRECTIONS.get((t[0], int(t[1]), t[2]) + r, t[2])
            rows[(t[0], int(t[1]), t[2])].append(r)
            # Brown's details column: '?' or 'unchecked' is no restriction
            d = ' '.join(t[7:]).strip("'\" ")
            free = d in ('', '?', 'unchecked') or 'all oxidation states' in d
            note[(t[0], int(t[1]), t[2]) + r] = '' if free else d
    year = {}
    for l in lines:
        m = re.match(r"^\s*([a-z]{1,2})\s+'.*?\((\d{4})\)", l)
        if m:
            year[m.group(1)] = int(m.group(2))
    table = json.loads(TABLE.read_text())
    common = json.loads(COMMON.read_text())
    gagne = json.loads(GAGNE.read_text(encoding='utf-8'))
    one = {m: v[0] for m, v in common.items()
           if len(v) == 1 and v[0] > 0
           and sorted({int(x) for x in gagne.get(m, {})}) == v}
    excluded = {k for k in json.loads(EXCLUDED.read_text()) if not k.startswith('_')}
    bad, ties = [], []
    soft = read_softnc1(softnc1) if softnc1 else None
    g21 = read_gagne2021(gagne2021) if gagne2021 else None
    if g21 is not None:
        for key, (_, _, _, n) in g21.items():
            k = str(key)
            used = table.get(k, {}).get('reference') == 'Gagne2021'
            others = [r for r in rows.get(key, []) if r[0] == -3]
            if n >= G21_REPLACE and not used:
                bad.append((k, f'Gagne (2021) fits this pair on {n} polyhedra; the table does not use it'))
            elif n < G21_FILL and used:
                bad.append((k, f'Gagne (2021) fits this pair on only {n} polyhedra'))
            elif G21_FILL <= n < G21_REPLACE and used and others:
                bad.append((k, f'Gagne (2021) on {n} polyhedra replaces Brown rows {others}'))
            elif G21_FILL <= n < G21_REPLACE and not used and k not in table:
                bad.append((k, f'nothing else gives this pair; Gagne (2021) on {n} polyhedra should fill it'))
    if soft is not None:
        for (m, vm, x), (vx, n, b, r0) in soft.items():
            # pseudo-atoms: N of a cyanide (Nx), H as X-rays place it (Hx),
            # ammonium with H unresolved (Nh)
            if m == x or m in PSEUDO or x in PSEUDO or vx != EIR_ANION.get(x) or n < 3:
                continue
            published = [r for r in rows.get((m, vm, x), [])
                         if r[0] == vx and r[3] not in UNPUBLISHED]
            k = str((m, vm, x))
            if table.get(k, {}).get('reference') == 'Gagne2021':
                continue
            if not published and table.get(k, {}).get('reference') != 'ChenAdams2017_softNC1':
                bad.append((k, f'softNC1 ({n} environments) should fill this pair'))
    for k, e in table.items():
        key = ast.literal_eval(k)
        if e.get('reference') == 'Gagne2021':
            if key[2] != 'N' or e.get('anion_charge') != -3 \
                    or e.get('gagne2021_fit') not in G21_FIT.values() \
                    or not isinstance(e.get('n_polyhedra'), int) or e['n_polyhedra'] < G21_FILL:
                bad.append((k, 'a Gagne (2021) entry must be to N(3-), name its fit and '
                               f'rest on at least {G21_FILL} polyhedra'))
            elif g21 is not None:
                got = g21.get(key)
                if got is None or abs(got[0] - e['r0']) > 1e-9 or abs(got[1] - e['b']) > 1e-9 \
                        or got[2] != e['gagne2021_fit'] or got[3] != e['n_polyhedra']:
                    bad.append((k, f'does not match Gagne (2021) Table 1: {got}'))
            continue
        if e.get('reference') == 'ChenAdams2017_softNC1':
            if soft is None:
                continue
            got = soft.get(key)
            if got is None or got[0] != e.get('anion_charge') or abs(got[2] - e['b']) > 1e-9 \
                    or abs(got[3] - e['r0']) > 1e-9 or got[1] != e.get('n_environments') or got[1] < 3:
                bad.append((k, f'does not match Table S1: {got}'))
            elif any(r[0] == got[0] and r[3] not in UNPUBLISHED for r in rows.get(key, [])):
                bad.append((k, 'a published Brown or Gagne row exists; softNC1 should not be used'))
            continue
        if k in NOT_IN_BROWN_2020:
            ref, r0, b = NOT_IN_BROWN_2020[k]
            if e.get('reference') != ref or abs(e['r0'] - r0) > 1e-9 or abs(e['b'] - b) > 1e-9:
                bad.append((k, f'expected {ref} {r0}/{b}'))
            continue
        q, code = e.get('anion_charge'), e.get('brown_code')
        if q is None or q != EIR_ANION.get(key[2]):
            bad.append((k, f'anion_charge {q}, Eir gives {key[2]} {EIR_ANION.get(key[2])}'))
            continue
        if e.get('valence_in_source') == 'unstated':
            # #13: Brese and O'Keeffe, valence unstated, one-valence elements
            src = [r for r in rows.get((key[0], 9, key[2]), []) if r[0] == q
                   and r[3] == 'b' and abs(r[1] - e['r0']) < 1e-6
                   and abs(r[2] - e['b']) < 1e-6]
            if code != 'b' or not src:
                bad.append((k, f"no 'b' row with the valence unstated at {q:+d}, "
                               f"R0 {e['r0']}, b {e['b']}"))
            elif one.get(key[0]) != key[1]:
                bad.append((k, f'{key[0]} has common valences {common.get(key[0])} and '
                               f'Gagne surveys {sorted(gagne.get(key[0], {}))}; unstated '
                               'rows serve only an element with one'))
            elif any(r[0] == q for r in rows.get(key, [])):
                bad.append((k, 'Brown gives this pair at a stated valence'))
            continue
        here = [r for r in rows.get(key, []) if r[0] == q]
        hit = [r for r in here if r[3] == code and abs(r[1] - e['r0']) < 1e-6
               and abs(r[2] - e['b']) < 1e-6]
        if not hit:
            bad.append((k, f"no {code!r} row at {q:+d} with R0 {e['r0']}, b {e['b']}"))
            continue
        want = (e['reference'] == 'Gagne2015') == (code == 'bs')
        if not want:
            bad.append((k, f"reference {e['reference']!r} with code {code!r}"))
            continue
        if e['reference'] == 'Gagne2015':
            continue
        if any(r[3] == 'bs' for r in here):
            bad.append((k, 'Gagne and Hawthorne (2015) give this pair; the table does not use it'))
            continue
        others = [r for r in here if r[3] != 'bs']
        best = min(rank(r[3], '') for r in others)
        if rank(code, '') != best:
            bad.append((k, f'merge rule picks rank {best}, table has {code!r}'))
        else:
            tied = [r for r in others if rank(r[3], '') == best]
            if len({(r[1], r[2]) for r in tied}) < 2:
                continue
            sources = {r[3] for r in tied}
            if len(sources) > 1 and best < 3:
                # different published sources: the most recent, unless
                # Brown restricts it to a context
                free = [r for r in tied if not note.get(key + r)]
                pick = max(free or tied, key=lambda r: year.get(r[3], 0))
                if pick[3] != code:
                    bad.append((k, f"of equal-rank rows {[(r[1], r[2], r[3], year.get(r[3])) for r in tied]} "
                                   f"the most recent unrestricted is {pick[3]!r}; table has {code!r}"))
                    continue
            ties.append((k, code, [(r[1], r[2], r[3]) for r in tied]))
    # #13: every Brese and O'Keeffe row with the valence unstated that the
    # rule admits is in the table
    for (m, v9, x), rs in rows.items():
        if v9 != 9 or m not in one:
            continue
        k = str((m, one[m], x))
        for r in rs:
            if (r[3] == 'b' and r[0] == EIR_ANION.get(x) and k not in table
                    and k not in excluded
                    and not any(s[0] == r[0] for s in rows.get((m, one[m], x), []))):
                bad.append((k, f"the unstated-valence 'b' row (R0 {r[1]}, b {r[2]}) "
                               'should fill this pair'))
    print(f'{len(table)} entries; {len(bad)} fail; {len(ties)} equal-rank choices')
    for k, why in bad:
        print('  FAIL', k, why)
    for k, code, opts in ties:
        print('  tie ', k, 'takes', code, 'of', opts)
    return 1 if bad else 0


if __name__ == '__main__':
    args = sys.argv[1:]
    g21 = None
    if '--gagne2021' in args:
        i = args.index('--gagne2021')
        g21 = args[i + 1]
        del args[i:i + 2]
    if len(args) not in (1, 2):
        sys.exit(__doc__)
    sys.exit(main(*args, gagne2021=g21))
