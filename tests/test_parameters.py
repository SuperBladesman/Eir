"""The bond valence parameter table, and what Eir does where it has no entry.

The table is keyed (cation, valence, anion) without the anion's charge, so
each entry records the charge it was fitted for. Until 2.0.46 the table held
rows fitted for other anion charges (Brown's Pr3+-Se(1-) used for Pr3+-Se(2-))
and 32 values labelled Brown (2020) that are in none of the 2009, 2011 and
2020 releases of Brown's compilation. Chen and Adams (2017) then fill gaps and
replace unpublished values. The structures here are small and synthetic.
"""
import ast
import json
from pathlib import Path

import pytest

import eir

DATA = Path(__file__).resolve().parents[1] / 'Data'
# the charge Eir gives each anion (ALWAYS_ANION and AMPHOTERIC_ANION)
ANION = {'O': -2, 'F': -1, 'Cl': -1, 'Br': -1, 'I': -1, 'S': -2, 'Se': -2,
         'Te': -2, 'N': -3, 'P': -3, 'As': -3, 'H': -1, 'C': -4, 'Si': -4,
         'B': -3}


@pytest.fixture(scope='module')
def table():
    return json.loads((DATA / 'bvs_parameters.json').read_text())


def test_every_entry_is_for_the_charge_eir_gives_its_anion(table):
    wrong = [k for k, v in table.items()
             if v.get('anion_charge') != ANION.get(ast.literal_eval(k)[2])]
    assert not wrong, wrong[:10]


def test_every_entry_names_its_source(table):
    refs = {v['reference'] for v in table.values()}
    assert refs == {'Gagne2015', 'Gagne2021', 'Brown_2020', 'Brown_2009_Table2_ref54',
                    'ChenAdams2017_softNC1', 'GilsonBurns2021'}, refs
    assert all(v.get('brown_code') for v in table.values()
               if v['reference'] in ('Gagne2015', 'Brown_2020'))
    # Chen and Adams (2017) fits are used only where at least three
    # environments were fitted
    assert all(v.get('n_environments', 0) >= 3 for v in table.values()
               if v['reference'] == 'ChenAdams2017_softNC1')


def test_published_fits_outrank_unpublished_values(table):
    # Ni3+-O: Brown lists only his private communication (1.75, b 0.37);
    # Chen and Adams (2017) fit 15 environments
    ni = table["('Ni', 3, 'O')"]
    assert ni['reference'] == 'ChenAdams2017_softNC1'
    assert (ni['r0'], ni['b']) == (1.6565, 0.414)
    # Np4+-O: Gilson and Burns (2021), refitted on well-refined Np(IV)
    # structures, in place of Zachariasen (1978)
    np4 = table["('Np', 4, 'O')"]
    assert (np4['reference'], np4['r0'], np4['b']) == ('GilsonBurns2021', 2.054, 0.417)


def test_the_excluded_entries_are_not_in_the_table(table):
    gone = json.loads((DATA / 'bvs_parameters_excluded.json').read_text())
    gone.pop('_about')
    assert gone and all(v.get('reason') for v in gone.values())
    for k, v in gone.items():
        if k in table:
            # replaced, or removed and later filled: the table holds a
            # different value from another source, and the reason says so
            assert ('replaced' in v['reason'] or 'now takes' in v['reason']), k
            assert (table[k]['r0'], table[k]['b']) != (v['r0'], v['b']), k


def cif(name, a, cat, cq, an, aq, anion_at):
    return '\n'.join([
        f'data_{name}', f'_cell_length_a {a}', f'_cell_length_b {a}',
        f'_cell_length_c {a}', '_cell_angle_alpha 90', '_cell_angle_beta 90',
        '_cell_angle_gamma 90', "_symmetry_space_group_name_H-M 'F m -3 m'",
        'loop_', '_atom_type_symbol', '_atom_type_oxidation_number',
        f'{cat}{cq}+ {cq}', f'{an}{-aq}- {aq}',
        'loop_', '_atom_site_label', '_atom_site_type_symbol',
        '_atom_site_fract_x', '_atom_site_fract_y', '_atom_site_fract_z',
        '_atom_site_occupancy',
        f'{cat}1 {cat}{cq}+ 0 0 0 1', f'{an}1 {an}{-aq}- {anion_at} 1']) + '\n'


@pytest.mark.parametrize('name, text', [
    # no Ra-O parameters at any valence
    ('rao', cif('rao', 5.58, 'Ra', 2, 'O', -2, '0.5 0.5 0.5')),
    # no Pm3+-O parameters in any source Eir uses
    ('pmo', cif('pmo', 5.10, 'Pm', 3, 'O', -2, '0.5 0.5 0.5')),
    # no Pr4+-O row in any source Eir uses
    ('pro2', cif('pro2', 5.39, 'Pr', 4, 'O', -2, '0.25 0.25 0.25')),
])
def test_no_parameters_is_not_assessed_not_expunged(tmp_path, name, text):
    p = tmp_path / f'{name}.cif'
    p.write_text(text)
    r = eir.check(p)
    assert r.tier == 'NOT_ASSESSED', (r.tier, r.reason)
    assert r.reason == 'no_bond_valence_parameters', r.reason


def test_the_anion_radii_are_shannons():
    # Shannon (1976), effective ionic radii; #64
    import json
    from pathlib import Path
    want = {'O': {'-2': {'2': 1.35, '3': 1.36, '4': 1.38, '6': 1.40, '8': 1.42}},
            'F': {'-1': {'2': 1.285, '3': 1.30, '4': 1.31, '6': 1.33}},
            'Cl': {'-1': {'6': 1.81}}, 'Br': {'-1': {'6': 1.96}},
            'I': {'-1': {'6': 2.20}}, 'S': {'-2': {'6': 1.84}},
            'Se': {'-2': {'6': 1.98}}, 'Te': {'-2': {'6': 2.21}},
            'N': {'-3': {'4': 1.46}}}
    table = json.loads((Path(__file__).resolve().parents[1] / 'Data'
                        / 'shannon_radii.json').read_text(encoding='utf-8'))
    for el, qs in want.items():
        for q, cns in qs.items():
            assert table[el][q] == cns, (el, q, table[el][q])


def test_unstated_valence_rows_serve_one_valence_elements_only(table):
    # #13: Brese and O'Keeffe (1991) rows Brown lists with the valence
    # unstated, only for an element with one valence in Eir's common
    # oxidation states and in Gagne's surveys, where nothing else gives the pair
    common = json.loads((DATA / 'common_oxidation_states.json').read_text())
    gagne = json.loads((DATA / 'gagne_bond_lengths.json').read_text(encoding='utf-8'))
    rows = {ast.literal_eval(k): v for k, v in table.items()
            if v.get('valence_in_source') == 'unstated'}
    # 53 in 2.0.50; Ag+-N gave way to Gagne (2021) in 2.0.51 (#77)
    assert len(rows) == 52
    for (m, v, x), e in rows.items():
        assert (e['reference'], e['brown_code']) == ('Brown_2020', 'b')
        assert common[m] == [v] and sorted({int(q) for q in gagne[m]}) == [v], m
    # multivalent elements that the common-states table lists once
    assert not {m for m, _, _ in rows} & {'Nb', 'W', 'Ru', 'Bi', 'P'}


def test_gdn_is_assessed_with_brese_and_okeeffe(tmp_path):
    p = tmp_path / 'gdn.cif'
    from test_reading import cif
    p.write_text(cif('gdn', (4.99, 4.99, 4.99, 90, 90, 90), 'F m -3 m',
                     [('Gd1', 'Gd3+', 0, 0, 0, 1), ('N1', 'N3-', 0.5, 0.5, 0.5, 1)],
                     [('Gd3+', 3), ('N3-', -3)]))
    r = eir.check(p)
    assert r.code != 'R1', r.evidence
    gd = r.sites[r.sites['element'] == 'Gd'].iloc[0]
    assert abs(float(gd['bvs']) - 3.0) < 0.3


def test_the_estimate_bands_are_measured():
    # #68: tools/measure_bands.py re-measures ESTIMATE_BAND_AT_CN and
    # ESTIMATE_BAND_BORROWED from the Data folder; they must match it
    import importlib.util
    from pathlib import Path
    path = Path(__file__).resolve().parents[1] / 'tools' / 'measure_bands.py'
    spec = importlib.util.spec_from_file_location('measure_bands', path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert m.main(['--check']) == 0


def test_every_cation_radius_that_is_not_shannons_is_recorded():
    # #69: an interpolated radius is the straight line between the two
    # entries it names, which are in the table; a removed one is gone
    import json
    from pathlib import Path
    data = Path(__file__).resolve().parents[1] / 'Data'
    table = json.loads((data / 'shannon_radii.json').read_text(encoding='utf-8'))
    src = json.loads((data / 'shannon_radii_sources.json').read_text(encoding='utf-8'))
    n = 0
    for el, qs in src['interpolated'].items():
        for q, cns in qs.items():
            for cn, rec in cns.items():
                t = table[el][q]
                assert t[cn] == rec['radius'], (el, q, cn)
                assert t[str(rec['lo_cn'])] == rec['lo_radius'], (el, q, cn)
                assert t[str(rec['hi_cn'])] == rec['hi_radius'], (el, q, cn)
                assert rec['lo_cn'] < int(cn) < rec['hi_cn']
                assert not any(rec['lo_cn'] < int(c) < rec['hi_cn'] and c != cn for c in t)
                line = rec['lo_radius'] + (rec['hi_radius'] - rec['lo_radius']) * (
                    int(cn) - rec['lo_cn']) / (rec['hi_cn'] - rec['lo_cn'])
                assert round(line, 4) == rec['radius'], (el, q, cn)
                n += 1
    assert n == 9
    for r in src['removed']:
        el = r['ion'].rstrip('+').rstrip('0123456789')
        q = r['ion'][len(el):].rstrip('+')
        assert str(r['cn']) not in table.get(el, {}).get(q, {}), r


def test_the_radii_follow_the_agreed_rule():
    # #64 and #69: tools/audit_radii.py against Shannon's table, as pymatgen
    # distributes it, copied to tests/data
    import importlib.util
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location('audit_radii', root / 'tools' / 'audit_radii.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert m.main(['audit_radii.py', str(root / 'tests' / 'data' / 'shannon_1976.json')]) == 0


def test_well_sampled_nitride_pairs_take_gagne_2021(table):
    # #77: Gagne (2021), Chem. Sci. 12, 4599, Table 1, replaces any entry
    # where his fit rests on at least 10 nitride polyhedra and fills a pair
    # nothing else gives where it rests on at least 3 (NRM, 2 Dec 2026)
    g21 = {ast.literal_eval(k): v for k, v in table.items() if v['reference'] == 'Gagne2021'}
    assert len(g21) == 32
    assert {k[2] for k in g21} == {'N'} and all(v['anion_charge'] == -3 for v in g21.values())
    assert all(v['n_polyhedra'] >= 3 for v in g21.values())
    assert {v['gagne2021_fit'] for v in g21.values()} <= {
        'refined', 'R0 fixed to its predicted value', 'B fixed to its family average',
        'B fixed to its mean over all families, 0.422'}
    # a pair Eir could not assess before, and one it replaced
    w = table["('W', 6, 'N')"]
    assert (w['r0'], w['b'], w['n_polyhedra']) == (2.026, 0.399, 27)
    rb = table["('Rb', 1, 'N')"]
    assert (rb['r0'], rb['b'], rb['gagne2021_fit'], rb['n_polyhedra']) == (1.914, 0.639, 'refined', 29)
    gone = json.loads((DATA / 'bvs_parameters_excluded.json').read_text())
    old = gone["('Rb', 1, 'N')"]
    assert (old['r0'], old['b'], old['brown_code']) == (2.37, 0.37, 'b')
    assert '#77' in old['reason']
    # a pair changed twice keeps its earlier value
    assert gone["('Nb', 5, 'N')"]['replaced_before']['reference'] == 'Brown_2020'
    # a fit on two polyhedra does not replace Brese and O'Keeffe's Gd3+-N
    assert table["('Gd', 3, 'N')"]['reference'] == 'Brown_2020'
    # nor fill a pair on one (V5+-N)
    assert "('V', 5, 'N')" not in table



def test_every_cation_shannon_lists_has_a_radius(tmp_path):
    # #78: Fe(4+) (Shannon: CN 6, 0.585 A) was missing, so an SrFeO3 with its
    # valences stated was NOT_ASSESSED (R2, no ionic radius)
    table = json.loads((DATA / 'shannon_radii.json').read_text(encoding='utf-8'))
    assert table['Fe']['4'] == {'6': 0.585}
    p = tmp_path / 'srfeo3.cif'
    from test_reading import cif
    p.write_text(cif('srfeo3', (3.851, 3.851, 3.851, 90, 90, 90), 'P m -3 m',
                     [('Sr1', 'Sr2+', 0.5, 0.5, 0.5, 1), ('Fe1', 'Fe4+', 0, 0, 0, 1),
                      ('O1', 'O2-', 0.5, 0, 0, 1)],
                     [('Sr2+', 2), ('Fe4+', 4), ('O2-', -2)]))
    r = eir.check(p)
    assert (r.tier, r.code) == ('FLAG', 'M13'), (r.tier, r.code, r.evidence)
    assert r.evidence.startswith('Fe(4') and 'estimate' in r.evidence, r.evidence
    fe = r.sites[r.sites['element'] == 'Fe'].iloc[0]
    assert abs(float(fe['bvs']) - 4.0) < 0.4


def test_brown_s_misfiled_pm_iodide_row_is_read_as_pm_i(table, tmp_path):
    # bvparm2020 lists Zachariasen's Pm3+-I row (R0 2.82) as a second
    # Pm3+-Cl row (#85). Pm-Cl keeps 2.45; Pm-I takes 2.82 and says why.
    pmcl, pmi = table["('Pm', 3, 'Cl')"], table["('Pm', 3, 'I')"]
    assert (pmcl['r0'], pmcl['b'], pmcl['brown_code']) == (2.45, 0.4, 'p')
    assert (pmi['r0'], pmi['b'], pmi['brown_code'], pmi['anion_charge']) == (2.82, 0.4, 'p', -1)
    assert '#85' in pmi['brown_row_corrected']
    # ReO3-type PmI3 at the bond length that sums to 3 is assessed, not R1
    d = 2.82 - 0.40 * __import__('math').log(0.5)
    from test_reading import cif
    p = tmp_path / 'pmi3.cif'
    p.write_text(cif('pmi3', (2 * d,) * 3 + (90, 90, 90), 'P m -3 m',
                     [('Pm1', 'Pm3+', 0, 0, 0, 1), ('I1', 'I1-', 0.5, 0, 0, 1)],
                     [('Pm3+', 3), ('I1-', -1)]))
    r = eir.check(p)
    assert r.code != 'R1', r.evidence
    pm = r.sites[r.sites['element'] == 'Pm'].iloc[0]
    assert abs(float(pm['bvs']) - 3.0) < 0.02, pm['bvs']


# ---- #120: an unpublished value must at least agree with the ionic radii ----
RADIUS = {'O': 1.40, 'F': 1.33, 'Cl': 1.81, 'Br': 1.96}      # A, Shannon (1976), CN 6


def _over_the_radii(table):
    """{pair: how much longer a six-coordinate bond the entry implies is than
    the sum of the ionic radii, in A}, where both are known."""
    import math
    radii = json.loads((DATA / 'shannon_radii.json').read_text())
    out = {}
    for k, v in table.items():
        el, q, an = ast.literal_eval(k)
        r = radii.get(el, {}).get(str(q), {}).get('6')
        if an in RADIUS and 0 < q < 9 and isinstance(r, (int, float)):
            out[k] = v['r0'] - v['b'] * math.log(q / 6) - r - RADIUS[an]
    return out


def test_no_parameter_implies_a_bond_far_longer_than_the_radii(table):
    # Brown's private communications for Ta4+-O, Ti2+-F, Ru3+-F, Pb4+-Br and
    # Po4+-F were 0.26 to 0.45 A over; no published row is over 0.17
    over = _over_the_radii(table)
    assert len(over) > 400, len(over)
    assert max(over.values()) < 0.20, max(over.items(), key=lambda kv: kv[1])
    gone = json.loads((DATA / 'bvs_parameters_excluded.json').read_text())
    five = {k: v for k, v in gone.items() if '#120' in str(v) and k != '_about'}
    assert len(five) == 5 and min(_over_the_radii(five).values()) > 0.25, five


def test_tantalum_dioxide_is_not_assessed_without_a_parameter(tmp_path):
    # it was summed at 12 v.u. and flagged for it
    from test_reading import cif as any_cif, run
    r = run(tmp_path, any_cif('tao2', (4.7, 4.7, 3.1, 90, 90, 90), 'P 42/m n m',
                          [('Ta1', 'Ta4+', 0, 0, 0, 1), ('O1', 'O2-', 0.30, 0.30, 0, 1)],
                          [('Ta4+', 4), ('O2-', -2)]))
    assert (r.tier, r.code) == ('NOT_ASSESSED', 'R1'), (r.code, r.evidence)
