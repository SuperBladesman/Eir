"""Gagné's bond-length table (Data/gagne_bond_lengths.json).

Each entry's sample size counts coordination polyhedra; the bonds are that
number times the coordination number. Until 2.0.49 the field was called
n_bonds, and references c and d were each other's (#51). Summed by source,
the counts give each paper's published totals, which is how both were found.
"""
import json
import math
from collections import defaultdict
from pathlib import Path

import pytest

import eir

DATA = Path(__file__).resolve().parents[1] / 'Data'

GROUPS = {
    'alkali': {'Li', 'Na', 'K', 'Rb', 'Cs'},
    'alkaline earth': {'Be', 'Mg', 'Ca', 'Sr', 'Ba'},
    'lanthanides': {'La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy',
                    'Ho', 'Er', 'Tm', 'Yb', 'Lu'},
    'actinides': {'Th', 'U', 'Np', 'Am', 'Cm'},
    'hydrogen': {'H'},
    'groups 14-16': {'C', 'N', 'P', 'S', 'Se'},
    'group 17': {'Cl', 'Br', 'I'},
    'metalloids': {'B', 'Si', 'Ge', 'As', 'Sb', 'Te'},
    'post-transition': {'Al', 'Ga', 'In', 'Tl', 'Sn', 'Pb', 'Bi'},
}

# (source, group): (coordination polyhedra, bonds) as each paper's abstract
# gives them. Gagné & Hawthorne (2016) Acta Cryst. B72, 602; Gagné (2018)
# Acta Cryst. B74, 49; Gagné & Hawthorne (2018) Acta Cryst. B74, 79 (c) and
# 63 (d), whose text gives 5826 polyhedra for groups 14-16 where its
# abstract gives 5957; Gagné (2021) Chem. Sci. 12, 4599, as counted by
# Hawthorne & Gagné (2024) Acta Cryst. B80. Gagné & Hawthorne (2020) IUCrJ 7,
# 581 gives 7522 and 41 488 for the transition metals, where the table sums
# to 7523 and 41 494 (one six-coordinate polyhedron more), so they are left
# out.
PUBLISHED = {
    ('a', 'alkali'): (4859, 38594),
    ('a', 'alkaline earth'): (3038, 24487),
    ('b', 'lanthanides'): (1317, 10700),
    ('b', 'actinides'): (671, 4754),
    ('c', 'hydrogen'): (223, 452),
    ('c', 'groups 14-16'): (5826, 22784),
    ('c', 'group 17'): (248, 1394),
    ('d', 'metalloids'): (5279, 21761),
    ('d', 'post-transition'): (1821, 10723),
    ('f', 'nitrides'): (875, 4048),
}


@pytest.fixture(scope='module')
def table():
    return json.loads((DATA / 'gagne_bond_lengths.json').read_text(
        encoding='utf-8'))


def entries(table):
    for el, vs in table.items():
        if el.startswith('_'):
            continue
        for v, by_anion in vs.items():
            for anion, by_cn in by_anion.items():
                for cn, rec in by_cn.items():
                    yield el, int(v), anion, int(cn), rec


def group_of(el, ref):
    if ref == 'f':
        return 'nitrides'
    if ref == 'e':
        return 'transition metals'
    return next(g for g, s in GROUPS.items() if el in s)


def test_every_entry_counts_polyhedra(table):
    recs = [rec for *_, rec in entries(table)]
    assert len(recs) == 596
    assert not [r for r in recs if 'n_bonds' in r]
    assert all(isinstance(r['n_polyhedra'], int) and r['n_polyhedra'] > 0
               for r in recs)
    assert 'n_polyhedra' in table['_metadata']['fields']


def test_the_counts_add_up_to_each_papers_totals(table):
    # Where #79 took a record from the paper's raw bond lengths, which hold
    # a polyhedron fewer than its tables count, the totals use the count the
    # tables give (n_polyhedra_published).
    poly, bonds = defaultdict(int), defaultdict(int)
    for el, v, anion, cn, rec in entries(table):
        key = (rec['ref'], group_of(el, rec['ref']))
        n = rec.get('n_polyhedra_published', rec['n_polyhedra'])
        poly[key] += n
        bonds[key] += n * cn
    for key, (p, b) in PUBLISHED.items():
        assert (poly[key], bonds[key]) == (p, b), key


def test_each_reference_holds_its_own_paper(table):
    refs = table['_metadata']['references']
    assert 'Non-metals' in refs['c'] and 'B74, 79-96' in refs['c']
    assert 'Metalloids' in refs['d'] and 'B74, 63-78' in refs['d']
    for el, v, anion, cn, rec in entries(table):
        g = group_of(el, rec['ref'])
        if rec['ref'] == 'c':
            assert g in ('hydrogen', 'groups 14-16', 'group 17'), el
        if rec['ref'] == 'd':
            assert g in ('metalloids', 'post-transition'), el
        if rec['ref'] == 'e':
            assert el not in GROUPS['post-transition'], (el, v, cn)


def test_g6_states_its_sample_in_polyhedra():
    e = eir.engine
    row = {'element': 'Fe', 'valence': 3, 'cn': 4, 'min_bond_length': 1.5,
           'coords': '(0.125, 0.125, 0.125)',
           'bl_ratio_min': 0.80, 'bl_n_polyhedra': 65, 'bl_tier': 1,
           'bl_expected_min': 1.83, 'contact_above_floor': True}
    code, reason, evidence = e.classify_site(row, {})
    assert code == 'G6', (code, evidence)
    assert evidence.endswith('over 65 polyhedra, a ratio of 0.800'), evidence


def test_output_written_before_the_rename_still_gates():
    # Re-classifying a 2.0.48 table, whose column is bl_n_bonds, must not
    # switch G6 off for want of a sample size.
    e = eir.engine
    row = {'element': 'Fe', 'valence': 3, 'cn': 4, 'min_bond_length': 1.5,
           'coords': '(0.125, 0.125, 0.125)',
           'bl_ratio_min': 0.80, 'bl_n_bonds': 65, 'bl_tier': 1,
           'bl_expected_min': 1.83, 'contact_above_floor': True}
    code, reason, evidence = e.classify_site(row, {})
    assert code == 'G6', (code, evidence)


# #79: the 14 O2- configurations where the spreadsheet and Hawthorne & Gagne
# (2024, Table 2) disagreed, settled against each paper's tables and raw bond
# lengths. (element, valence, CN): the mean the file now holds.
CHECKED_79 = {
    ('P', 3, 3): 1.6561, ('Rb', 1, 10): 3.1421, ('Sn', 2, 5): 2.4513,
    ('Cu', 3, 4): 1.8462, ('Th', 4, 8): 2.4247, ('Np', 7, 6): 2.0482,
    ('Mg', 2, 5): 2.044, ('Pb', 2, 11): 2.8378, ('Tl', 1, 8): 2.9876,
    ('Os', 8, 6): 1.8804, ('Yb', 3, 6): 2.2169, ('Yb', 3, 7): 2.2923,
    ('Yb', 3, 8): 2.3387, ('Yb', 3, 10): 2.4675,
}


def test_the_fourteen_take_the_value_their_paper_supports(table):
    checked = {(el, v, cn): rec for el, v, anion, cn, rec in entries(table)
               if anion == 'O' and 'check' in rec}
    assert set(checked) == set(CHECKED_79)
    changed = set()
    for key, mean in CHECKED_79.items():
        rec = checked[key]
        c = rec['check']
        assert rec['mean'] == mean == c['raw_file_mean'], key
        assert c['issue'] == '#79' and c['reason'] and c['raw_file'], key
        assert c['hg2024'] is not None, key
        if c['decision'] == 'changed':
            changed.add(key)
            assert c['spreadsheet']['mean'] != mean, key
            assert round(mean, 3) == c['hg2024'], key
        else:
            assert c['decision'] == 'kept' and round(mean, 3) != c['hg2024'], key
        # a published count above the record's is the tables' count
        assert rec.get('n_polyhedra_published', rec['n_polyhedra']) >= rec['n_polyhedra']
    assert changed == {('P', 3, 3), ('Rb', 1, 10), ('Sn', 2, 5), ('Cu', 3, 4),
                       ('Th', 4, 8), ('Np', 7, 6)}


def test_sn2_radius_follows_its_corrected_mean():
    radii = json.loads((DATA / 'shannon_radii.json').read_text(encoding='utf-8'))
    table = json.loads((DATA / 'gagne_bond_lengths.json').read_text(encoding='utf-8'))
    o4 = radii['O']['-2']['4']
    assert radii['Sn']['2']['5'] == round(table['Sn']['2']['O']['5']['mean'] - o4, 3) == 1.071


PYROCHLORE = """data_y2ti2o7
_cell_length_a {a}
_cell_length_b {a}
_cell_length_c {a}
_cell_angle_alpha 90
_cell_angle_beta 90
_cell_angle_gamma 90
_symmetry_space_group_name_H-M 'F d -3 m:2'
_space_group_IT_number 227
loop_
_atom_type_symbol
_atom_type_oxidation_number
Y3+ 3
Ti4+ 4
O2- -2
loop_
_atom_site_label
_atom_site_type_symbol
_atom_site_fract_x
_atom_site_fract_y
_atom_site_fract_z
_atom_site_occupancy
Y1 Y3+ 0.5 0.5 0.5 1
Ti1 Ti4+ 0 0 0 1
O1 O2- {x} 0.125 0.125 1
O2 O2- 0.375 0.375 0.375 1
"""


def test_the_mean_bond_counts_every_bond(tmp_path):
    """Gagné's means are over every bond of a polyhedron, and M10 and M14
    compare a site's mean with them, so it has to be over every bond too.
    The Y of Y2Ti2O7 has two bonds at 2.186 A and six at 2.486 A, a mean of
    2.411 A. Until #114 each distinct distance counted once: 2.336 A."""
    a, x = 10.095, 0.3285
    p = tmp_path / 'y2ti2o7.cif'
    p.write_text(PYROCHLORE.format(a=a, x=x))
    r = eir.check(p)
    site = r.sites[r.sites['element'] == 'Y'].iloc[0]
    two = a * math.sqrt(3) / 8
    six = a * math.sqrt((0.5 - x) ** 2 + 2 * 0.125 ** 2)
    mean = (2 * two + 6 * six) / 8
    assert six - two > 0.25                       # or the test shows nothing
    assert (site['cn'], r.tier) == (8, 'ACCEPT')
    assert site['avg_bond_length'] == pytest.approx(mean, abs=2e-4)
    assert site['min_bond_length'] == pytest.approx(two, abs=2e-4)
    assert site['bl_delta_mean'] == pytest.approx(
        mean - site['bl_expected_mean'], abs=2e-4)
    assert site['bond_size_z'] == pytest.approx(
        (mean - site['bl_expected_mean']) / site['bl_expected_sd'], abs=5e-3)
