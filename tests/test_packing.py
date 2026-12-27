"""The packing gates' limits (#106): what is usual, what is rare and what is
impossible. Every structure here is constructed; KHF2 is built to its known
F-F distance."""
import pytest

import eir
from test_reading import cif, run

E = eir.engine


@pytest.mark.parametrize('cn, angle, shared, want', [
    (6, 90, False, True),      # AsF6(-)
    (6, 71, False, False),     # a perovskite with a shifted oxygen
    (6, 71, True, True),       # seen where two share it (Pauling's third rule)
    (5, 74.2, True, True),     # andalusite
    (4, 92, False, False),     # a crushed phosphate
    (12, 80, True, False),     # no small cation has twelve neighbours
])
def test_an_edge_is_judged_by_its_angle(cn, angle, shared, want):
    import math
    edge = 2 * 1.9 * math.sin(math.radians(angle / 2))
    assert E.polyhedron_edge(cn, 1.9, 1.9, edge, shared) is want


@pytest.mark.parametrize('pair, d, filled, usual, hard', [
    (('Ti', 4, 'Ti', 4), 2.38, 1.0, 2.40, 2.20),    # 0.74 of the radii: bonded?
    (('Ti', 4, 'Ti', 4), 1.90, 1.0, 2.40, 2.40),    # 0.59: too short for that
    (('Al', 3, 'Al', 3), 2.10, 1.0, 2.40, 2.057),   # 0.87
    (('Zn', 2, 'Ga', 3), 1.80, 1.0, 2.40, 2.20),    # a spinel's 8a and 16c
    (('Mo', 2, 'Mo', 2), 2.11, 1.0, 2.40, 2.002),   # a quadruple bond
    (('Mo', 6, 'Mo', 6), 2.11, 1.0, 2.40, 2.40),    # no electrons for one
    (('Tc', 3, 'Tc', 2), 2.13, 1.0, 2.40, 1.911),   # Tc2Br8(3-), #116
    (('Ta', 5, 'Ta', 5), 2.30, 1.0, 2.40, 2.40),    # 0.68 of the radii
    (('Ba', 2, 'Ba', 2), 2.38, 1.0, 2.40, 2.40),    # 0.55: never
    (('Ba', 2, 'Ba', 2), 2.38, 0.5, 2.40, 2.20),    # an average position
    (('B', 3, 'B', 3), 1.87, 1.0, 2.40, 1.428),     # a B-B bond
    (('B', 3, 'B', 3), 1.20, 1.0, 2.40, 2.05),
    (('Be', 2, 'Li', 1), 2.10, 1.0, 2.40, 2.05),
    (('Li', 1, 'Li', 1), 2.10, 1.0, 2.00, 2.00),
    (('B', 3, 'K', 1), 1.90, 1.0, 2.40, 2.40)])
def test_each_pair_of_cations_has_its_own_limits(pair, d, filled, usual, hard):
    assert E.cation_floor(*pair) == usual
    assert E.cation_hard_floor(*pair, d, filled) == pytest.approx(hard, abs=1e-3)


def hexafluoride(el, d):
    # NaMF6, rock salt of Na and MF6 octahedra with their axes along the cell
    a = 8.2
    return cif('mf6', (a,) * 3 + (90,) * 3, 'F m -3 m',
               [('Na1', 'Na1+', 0.5, 0.5, 0.5, 1), ('M1', f'{el}5+', 0, 0, 0, 1),
                ('F1', 'F1-', d / a, 0, 0, 1)],
               [('Na1+', 1), (f'{el}5+', 5), ('F1-', -1)])


def test_the_edge_of_a_hexafluoroarsenate_is_flagged_not_expunged(tmp_path):
    # As-F 1.65 A, so F-F 2.333 A at 90 degrees
    r = run(tmp_path, hexafluoride('As', 1.65))
    assert r.code != 'G2' and not r.tier.startswith('ACCEPT'), (r.code, r.evidence)
    assert 'F1-F1 2.333 A, limit 2.35 A' in str(r.structure['near_contact'])


def test_a_cell_too_small_is_not_excused_by_its_angles(tmp_path):
    # Nb-F is 1.88 A in NbF6(-). At 1.48 A the F-F edge is 2.093 A, under
    # what condemns (#120); at 1.64 A it is 2.319 A, and is flagged (#116)
    r = run(tmp_path, hexafluoride('Nb', 1.48))
    assert (r.tier, r.code) == ('EXPUNGE', 'G2'), (r.code, r.evidence)
    r = run(tmp_path, hexafluoride('Nb', 1.64), name='b.cif')
    assert (r.tier, r.code, r.reason) == ('FLAG', 'M16', 'anions_close'), (r.code, r.evidence)


def test_bifluoride_is_not_a_clash(tmp_path):
    r = run(tmp_path, cif('khf2', (5.67, 5.67, 6.81, 90, 90, 90), 'I 4/m c m',
                          [('K1', 'K1+', 0, 0, 0.25, 1), ('H1', 'H1+', 0, 0.5, 0, 1),
                           ('F1', 'F1-', 0.1416, 0.6416, 0, 1)],
                          [('K1+', 1), ('H1+', 1), ('F1-', -1)]))
    assert r.code != 'G2', r.evidence
    assert float(r.structure['polyanion_edge_min']) == pytest.approx(2.271, abs=0.01)


def interstitial(a, mn=0.2):
    # SrO with some Mn at (1/4, 1/4, 1/4), a*sqrt(3)/4 from the Sr
    return cif('sro', (a,) * 3 + (90,) * 3, 'F m -3 m',
               [('Sr1', 'Sr2+', 0, 0, 0, 0.9), ('O1', 'O2-', 0.5, 0.5, 0.5, 1),
                ('Mn1', 'Mn2+', 0.25, 0.25, 0.25, mn)],
               [('Sr2+', 2), ('Mn2+', 2), ('O2-', -2)])


def test_cations_between_the_two_limits_are_flagged(tmp_path):
    r = run(tmp_path, interstitial(5.20))
    assert (r.tier, r.code, r.reason) == ('FLAG', 'M16', 'cations_close'), (r.code, r.evidence)
    assert '2.252 A, limit 2.40 A' in r.evidence and 'filled' in r.evidence


def test_cations_below_the_hard_limit_are_expunged(tmp_path):
    # Sr 0.90 and Mn 0.45, 2.165 A apart, are together in 35% of cells or more
    r = run(tmp_path, interstitial(5.00, 0.45))
    assert (r.tier, r.code) == ('EXPUNGE', 'G5'), (r.code, r.evidence)
    assert '2.165 A, floor 2.20 A' in r.evidence


def test_cations_rarely_together_are_flagged_however_close(tmp_path):
    # #116: at 0.90 and 0.20, 10% of cells: the error of an occupancy
    r = run(tmp_path, interstitial(5.00, 0.2))
    assert (r.tier, r.code, r.reason) == (
        'FLAG', 'M11', 'occupancies_slightly_over'), (r.code, r.evidence)
    assert '2.165 A apart, occupancies sum to 1.100' in r.evidence


def two_oxygens(d, occ):
    # two O positions d apart, with no small cation beside them
    return cif('oo', (6.0,) * 3 + (90,) * 3, 'P 1',
               [('Ba1', 'Ba2+', 0, 0, 0, 1), ('O1', 'O2-', 0.5, 0.5, 0.5 - d / 12, occ),
                ('O2', 'O2-', 0.5, 0.5, 0.5 + d / 12, occ)],
               [('Ba2+', 2), ('O2-', -2)])


@pytest.mark.parametrize('d, occ, near', [(2.25, 0.8, True), (2.25, 1.0, True),
                                          (2.12, 1.0, True), (2.05, 0.8, False),
                                          (2.08, 1.0, False)])
def test_anions_between_the_two_limits_are_flagged(tmp_path, d, occ, near):
    # 2.10 A condemns (#120), 2.35 A is usual
    r = run(tmp_path, two_oxygens(d, occ))
    if near:
        assert r.tier not in ('EXPUNGE', 'ACCEPT'), (r.code, r.evidence)
        assert f'{d:.3f} A, limit 2.35 A' in str(r.structure['near_contact'])
    else:
        assert (r.tier, r.code) == ('EXPUNGE', 'G2'), (r.code, r.evidence)


def rutile(el, a, c, x, dz=0.0):
    return cif('rut', (a, a, c, 90, 90, 90), 'P 42/m n m',
               [('M1', f'{el}4+', 0, 0, 0, 1), ('O1', 'O2-', x, x, 0, 1)],
               [(f'{el}4+', 4), ('O2-', -2)])


def test_an_angle_never_makes_a_structure_acceptable(tmp_path):
    # TiO2 with its oxygen at 0.33, not 0.305: the shared edge is 2.209 A at
    # 73 degrees, which sound structures reach, and the oxygen is still wrong
    r = run(tmp_path, rutile('Ti', 4.594, 2.959, 0.33))
    assert not r.tier.startswith('ACCEPT'), (r.code, r.evidence)
    assert 'O1-O1 2.209 A' in str(r.structure['near_contact'])


def split_axis(xy):
    """BeO4 with an O-Be-O angle of 77 degrees, on the axis through xy."""
    x, y = xy
    return cif('beo4', (5.0, 5.0, 6.0, 90, 90, 120), 'P 3',
               [('Be1', 'Be2+', x, y, 0.3, 1), ('O1', 'O2-', x, y, 0.57333, 1),
                ('O2', 'O2-', x + 0.2367, y, 0.110900, 1)],
               [('Be2+', 2), ('O2-', -2)])


def test_the_verdict_does_not_depend_on_the_origin(tmp_path):
    # an atom on the axis at 1/3, 2/3 has images a rounding error apart, and
    # was counted twice there and once at 0, 0
    a = run(tmp_path, split_axis((0.3333, 0.6667)), name='a.cif')
    b = run(tmp_path, split_axis((0.0, 0.0)), name='b.cif')
    assert (a.tier, a.code) == (b.tier, b.code) == ('EXPUNGE', 'G2'), (a.evidence, b.evidence)


def stacked_borate(z):
    """Planar BO3 groups face to face, sharing no oxygen (YBO3-like)."""
    return cif('bo3', (4.85, 4.85, 2 * z, 90, 90, 120), 'P 63/m',
               [('Y1', 'Y3+', 0.33333, 0.66667, 0.25, 1), ('B1', 'B3+', 0, 0, 0.25, 1),
                ('O1', 'O2-', 0.32493, 0.13785, 0.25, 1)],
               [('Y3+', 3), ('B3+', 3), ('O2-', -2)])


def test_two_borons_that_share_no_oxygen_are_flagged(tmp_path):
    r = run(tmp_path, stacked_borate(2.27))
    assert not r.tier.startswith('ACCEPT'), (r.code, r.evidence)
    assert 'B1-B1 2.270 A, limit 2.40 A' in str(r.structure['near_contact'])


def pyroborate(d):
    """Two BO3 sharing O1, the borons d apart, in an open cell of Ba."""
    import math
    a, h = 9.0, math.sqrt(1.40 ** 2 - (d / 2) ** 2)
    c, s60 = 0.5, math.sqrt(3) / 2
    at = lambda x, y, z=0.0: (0.5 + x / a, 0.5 + y / a, 0.5 + z / a)
    ang = math.atan2(h, d / 2)
    out = [('B1', 'B3+', *at(-d / 2, 0), 1), ('B2', 'B3+', *at(d / 2, 0), 1),
           ('O1', 'O2-', *at(0, h), 1), ('Ba1', 'Ba2+', 0, 0, 0, 1),
           ('Ba2', 'Ba2+', 0.5, 0, 0.1, 1)]
    for k, (cx, sg) in enumerate(((-d / 2, 1), (d / 2, -1))):
        base = ang if sg == 1 else math.pi - ang
        for m, t in enumerate((2 * math.pi / 3, -2 * math.pi / 3)):
            out.append((f'O{2 + 2 * k + m}', 'O2-', *at(
                cx + 1.36 * math.cos(base + t), 1.36 * math.sin(base + t)), 1))
    return cif('b2o5', (a,) * 3 + (90,) * 3, 'P 1', out,
               [('Ba2+', 2), ('B3+', 3), ('O2-', -2)])


def test_two_borons_that_share_a_corner_are_not_close(tmp_path):
    r = run(tmp_path, pyroborate(2.33))
    assert r.code != 'G5', (r.code, r.evidence)
    near = r.structure['near_contact']
    assert near is None or near != near or 'B1-B2' not in str(near)


def test_a_split_cation_is_not_two_cations_sharing_an_edge(tmp_path):
    # Nb split over two half-filled positions 0.3 A apart: its F-F edge at 71
    # degrees belongs to one cation, for which 73 is the least
    import math
    a, r_, t = 9.0, 1.95, math.radians(35.5)
    sites = [('Ba1', 'Ba2+', 0, 0, 0, 1), ('Nb1', 'Nb5+', 0.5, 0.5, 0.5 + 0.15 / a, 0.5),
             ('Nb2', 'Nb5+', 0.5, 0.5, 0.5 - 0.15 / a, 0.5)]
    xyz = [(r_ * math.cos(t), r_ * math.sin(t), 0), (r_ * math.cos(t), -r_ * math.sin(t), 0),
           (-r_, 0, 0), (0, 0, r_ + 0.1), (0, 0, -r_ - 0.1), (-0.3, 1.95, 0)]
    sites += [(f'O{k}', 'O2-', *(0.5 + v / a for v in p), 1) for k, p in enumerate(xyz, 1)]
    r = run(tmp_path, cif('split', (a,) * 3 + (90,) * 3, 'P 1', sites,
                          [('Ba2+', 2), ('Nb5+', 5), ('O2-', -2)]))
    assert (r.tier, r.code) == ('EXPUNGE', 'G2'), (r.code, r.evidence)


# ---- #116: EXPUNGE is for the physically implausible ------------------------
@pytest.mark.parametrize('el1, el2, d, want', [
    ('O', 'O', 1.02, 'implausible'), ('O', 'O', 1.10, 'bond'), ('O', 'O', 1.21, 'bond'),
    ('O', 'O', 1.47, 'bond'), ('O', 'O', 1.64, 'bond'),
    ('O', 'O', 1.80, 'implausible'), ('O', 'O', 2.09, 'implausible'), ('O', 'O', 2.11, 'close'),
    ('O', 'O', 2.21, 'close'), ('F', 'O', 2.21, 'close'),
    ('N', 'O', 1.24, 'bond'), ('O', 'N', 1.60, 'implausible'),
    ('N', 'N', 1.17, 'bond'), ('N', 'N', 1.45, 'bond'), ('N', 'N', 1.70, 'implausible'),
    ('P', 'P', 2.21, 'bond'), ('P', 'P', 2.00, 'implausible'),
    ('S', 'S', 2.05, 'bond'), ('O', 'S', 2.30, 'implausible'),
    ('S', 'O', 1.47, 'bond'), ('Cl', 'O', 1.43, 'bond'), ('I', 'O', 1.80, 'bond'),
    ('S', 'O', 1.20, 'implausible'), ('S', 'O', 1.90, 'implausible'),
    ('O', 'F', 1.42, 'implausible'),
    ('Cl', 'Cl', 2.25, 'implausible'), ('H', 'H', 1.60, 'close')])
def test_what_a_distance_alone_says_of_two_anions(el1, el2, d, want):
    assert E.anion_pair_verdict(el1, el2, d) == want
    assert E.anion_pair_verdict(el2, el1, d) == want


@pytest.mark.parametrize('d, tier, code', [
    (1.45, 'FLAG', 'M16'),        # a peroxide's bond, or a wrong atom
    (1.80, 'EXPUNGE', 'G2'),      # no bond and no contact
    (0.90, 'EXPUNGE', 'G2')])
def test_two_oxides_at_the_length_of_a_bond_are_flagged(tmp_path, d, tier, code):
    # charges stated and balanced, so no homopolar unit is read
    r = run(tmp_path, cif('ooo', (6.0,) * 3 + (90,) * 3, 'P 1',
                          [('Ti1', 'Ti4+', 0, 0, 0, 1), ('O1', 'O2-', 0.5, 0.5, 0.5 - d / 12, 1),
                           ('O2', 'O2-', 0.5, 0.5, 0.5 + d / 12, 1)],
                          [('Ti4+', 4), ('O2-', -2)]))
    if code == 'M16':
        assert r.tier not in ('EXPUNGE',) and not r.tier.startswith('ACCEPT')
        assert 'anions at a bond length' in str(r.structure['near_contact_ions'])
    else:
        assert (r.tier, r.code) == (tier, code), (r.code, r.evidence)


def test_the_bond_floor_rises_with_the_size_of_the_ions():
    f = E.sized_contact_floor
    assert f('C', 'O') == E.contact_floor('C', 'O') == 1.20
    assert f('N', 'O') == E.contact_floor('N', 'O') == 1.05
    assert f('Ta', 'O') == pytest.approx(1.416, abs=0.01)
    assert f('U', 'O') == pytest.approx(1.572, abs=0.01)
    # below every real multiple bond: uranyl 1.70, vanadyl 1.57, molybdenyl 1.67,
    # osmyl 1.68 A
    assert f('U', 'O') < 1.70 and f('V', 'O') < 1.55 and f('Mo', 'O') < 1.65
    assert f('Os', 'O') < 1.66 and f('Cr', 'O') < 1.55 and f('Mn', 'O') < 1.55
    # the smallest of several ligands sets it, in any order
    assert f('Ta', 'O,S') == f('Ta', 'S,O') == f('Ta', 'O')
    # a missing value from a CSV is no ligand list, and the sums keep 1.20 A
    assert f('Ta', float('nan')) == E.contact_floor('Ta', 'O') == 1.20


def test_a_heavy_ion_on_top_of_its_oxygen_is_expunged(tmp_path):
    # Ta(4+) has no measured bond lengths, so G6 is silent and 1.31 A passed
    # the old floor of 1.20 A (COD 1533463: FLAG, with a sum of 31)
    a = 9.0
    o = [(1.31, 0, 0), (-1.95, 0, 0), (0, 1.95, 0), (0, -1.95, 0), (0, 0, 1.95), (0, 0, -1.95)]
    sites = [('Ta1', 'Ta4+', 0.5, 0.5, 0.5, 1)] + [
        (f'O{k}', 'O2-', *(round(0.5 + v / a, 5) for v in p), 1) for k, p in enumerate(o, 1)]
    r = run(tmp_path, cif('ta', (a,) * 3 + (90,) * 3, 'P 1', sites, [('Ta4+', 4), ('O2-', -2)]))
    assert (r.tier, r.code) == ('EXPUNGE', 'G1'), (r.code, r.evidence)


def octahedron(occ, short=1.0, k_occ=1.0):
    # KO6 at 2.80 A with a seventh O at `short` A along the diagonal
    a, q = 10.0, short / 3 ** 0.5 / 10.0
    o = [(0.78, .5, .5), (0.22, .5, .5), (.5, 0.78, .5), (.5, 0.22, .5), (.5, .5, 0.78), (.5, .5, 0.22)]
    sites = [('K1', 'K1+', .5, .5, .5, k_occ)] + [(f'O{i}', 'O2-', *p, 1) for i, p in enumerate(o, 1)]
    sites += [('O7', 'O2-', round(.5 + q, 5), round(.5 + q, 5), round(.5 + q, 5), occ)]
    return cif('ko', (a,) * 3 + (90,) * 3, 'P 1', sites, [('K1+', 1), ('O2-', -2)])


@pytest.mark.parametrize('occ, tier, code', [
    (0.25, 'NOT_ASSESSED', 'R4'), (0.35, 'EXPUNGE', 'G1'), (1.0, 'EXPUNGE', 'G1')])
def test_a_cation_and_anion_rarely_together_are_flagged(tmp_path, occ, tier, code):
    r = run(tmp_path, octahedron(occ))
    assert (r.tier, r.code) == (tier, code), (r.code, r.evidence)
    if code == 'R4':     # K is the only cation, so there is no index left
        assert 'shortest contact 1.000 A' in r.evidence and 'less than 30%' in r.evidence


def test_a_rare_contact_is_flagged_where_other_cations_carry_the_index(tmp_path):
    text = octahedron(0.25).replace('K1 K1+', 'Mg9 Mg2+ 0 0 0 1\nK1 K1+')
    assert 'Mg9' in text
    r = run(tmp_path, text)
    assert r.tier not in ('EXPUNGE', 'ACCEPT'), (r.code, r.evidence)
    k = r.sites.set_index('site_label').loc['K1']
    assert k['pgrm_reason'] in ('contact_rarely_together', 'no_index'), k['pgrm_reason']


def test_a_whole_polyhedron_too_small_is_expunged_whatever_the_valence(tmp_path):
    def mgo(a):
        return cif('mgo', (a,) * 3 + (90,) * 3, 'F m -3 m',
                   [('Mg1', 'Mg2+', 0, 0, 0, 1), ('O1', 'O2-', 0.5, 0.5, 0.5, 1)],
                   [('Mg2+', 2), ('O2-', -2)])
    # half the volume of MgO; its shortest bond is only 0.853 of the shortest
    # measured, which alone would flag it
    r = run(tmp_path, mgo(3.30), name='a.cif')
    assert (r.tier, r.reason) == ('EXPUNGE', 'polyhedron_below_measured_size'), r.evidence
    # 13% short is doubtful, not implausible: FLAG, and never accepted
    r = run(tmp_path, mgo(3.66), name='b.cif')
    assert r.tier == 'FLAG', (r.code, r.evidence)


def test_a_wrong_charge_does_not_make_a_polyhedron_too_small():
    # arsenate, As-O 1.69 A, written As(3+): measured at 2.05 A for As(3+) at
    # CN 4, but at 1.69 A for As(5+)
    row = {'element': 'As', 'valence': 3, 'cn': 4, 'ligand_types': 'O'}
    lm = E._least(row, 'mean')
    assert lm == pytest.approx(1.687, abs=0.01)
    # Mn(7+) is not measured at CN 6, so nothing is said of Mn at CN 6
    assert E._least(dict(row, element='Mn', cn=6), 'mean') is None
    assert E._least(dict(row, ligand_types='N,O'), 'mean') is None


def test_every_new_reason_has_a_sentence_of_its_own():
    from eir.explain import _reason_sentence
    row = {'element': 'K', 'valence': 1, 'cn': 6, 'ligand_types': 'O'}
    seen = set()
    for code, reason in (('M8', 'contact_short_of_measured'), ('M11', 'contact_rarely_together'),
                         ('M16', 'anions_at_bond_length'), ('M17', 'coordination_incomplete'),
                         ('G6', 'polyhedron_below_measured_size'),
                         ('G6', 'contact_below_measured_minimum')):
        w = _reason_sentence(code, reason, row)
        assert w and w not in seen and len(w) > 40, (code, reason, w)
        seen.add(w)


def nitrate(tn, to, loop):
    # NO3 in a 9 A cube with a caesium: N-O 1.24 A, O...O 2.148 A
    import math
    a = 9.0
    o = [(0.5 + 1.24 * math.cos(math.radians(t)) / a, 0.5 + 1.24 * math.sin(math.radians(t)) / a)
         for t in (90, 210, 330)]
    sites = [('Cs1', loop[0][0], 0.5, 0.5, 0.2, 1), ('N1', tn, 0.5, 0.5, 0.5, 1)]
    sites += [(f'O{k}', to, round(x, 5), round(y, 5), 0.5, 1) for k, (x, y) in enumerate(o, 1)]
    return cif('no3', (a,) * 3 + (90,) * 3, 'P 1', sites, loop)


def test_a_nitrate_read_as_a_nitride_and_oxides_is_flagged(tmp_path):
    # N3- beside O2-: the N-O are bonds, and the O...O of 2.148 A, under the
    # limit that condemns, are as far apart as those bonds put them
    r = run(tmp_path, nitrate('N3-', 'O2-', [('Cs1+', 1), ('N3-', -3), ('O2-', -2)]))
    assert r.tier != 'EXPUNGE' and not r.tier.startswith('ACCEPT'), (r.code, r.evidence)
    near = str(r.structure['near_contact'])
    assert '1.240 A' in near, near
    # read as N5+, it is a nitrate, and nothing is close
    r = run(tmp_path, nitrate('N5+', 'O2-', [('Cs1+', 1), ('N5+', 5), ('O2-', -2)]), name='b.cif')
    assert r.tier != 'EXPUNGE', (r.code, r.evidence)


def test_a_bond_to_hydrogen_read_as_a_hydride_does_not_condemn(tmp_path):
    # BH4(-), B-H 1.15 A, with its H read as H(-)
    q = round(1.15 / 3 ** 0.5 / 8.0, 5)
    sites = [('K1', 'K1+', 0, 0, 0, 1), ('B1', 'B3+', 0.5, 0.5, 0.5, 1)]
    sites += [(f'H{k}', 'H1-', 0.5 + x * q, 0.5 + y * q, 0.5 + z * q, 1) for k, (x, y, z) in
              enumerate(((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)), 1)]
    r = run(tmp_path, cif('kbh4', (8.0,) * 3 + (90,) * 3, 'P 1', sites,
                          [('K1+', 1), ('B3+', 3), ('H1-', -1)]))
    assert r.tier not in ('EXPUNGE', 'ACCEPT'), (r.code, r.evidence)


def test_the_floor_is_that_of_the_two_atoms_in_contact():
    # a nitrate N whose shell Eir also gave an iodide: N-O at 1.13 A is judged
    # on the N-O floor, not N-I's; S-O at 1.06 A is impossible whatever the shell
    row = {'element': 'N', 'valence': 5, 'cn': 4, 'ligand_types': 'I,O', 'coords': '(0, 0, 0)',
           'min_bond_length': 4.0, 'contact_above_floor': True, 'min_bond_together': 1.13,
           'min_bond_together_to': 'O', 'is_dominant_species': True}
    assert E.classify_site(row, {})[0] != 'G1'
    row.update(element='S', valence=4, ligand_types='F,O', min_bond_together=1.06)
    assert E.classify_site(row, {})[0] == 'G1'
    row.update(min_bond_together_to='H')           # S-H is 1.34 A
    assert E.classify_site(row, {})[0] != 'G1'
    row.update(element='Ti', min_bond_together=0.77)
    assert E.classify_site(row, {})[0] == 'G1'     # and Ti-H 1.7 A


def spinel(a, u, ions, site16):
    # 8a and 32e of F d -3 m, origin 2, with the octahedral cation on 16d or,
    # wrongly, 16c
    x = {'d': 0.5, 'c': 0.0}[site16]
    (a_, va), (b_, vb) = ions
    return cif('sp', (a,) * 3 + (90,) * 3, 'F d -3 m:2',
               [('A1', f'{a_}{va}+', 0.125, 0.125, 0.125, 1), ('B1', f'{b_}{vb}+', x, x, x, 1),
                ('O1', 'O2-', u, u, u, 1)], [(f'{a_}{va}+', va), (f'{b_}{vb}+', vb), ('O2-', -2)])


@pytest.mark.parametrize('a, u, ions', [
    (8.334, 0.2617, (('Zn', 2), ('Ga', 3))), (8.086, 0.2636, (('Zn', 2), ('Al', 3))),
    (8.327, 0.2616, (('Zn', 2), ('Cr', 3))), (8.084, 0.2631, (('Co', 2), ('Co', 3))),
    (8.086, 0.2623, (('Mg', 2), ('Al', 3)))])
def test_a_spinel_on_the_wrong_origin_is_expunged(tmp_path, a, u, ions):
    r = run(tmp_path, spinel(a, u, ions, 'c'), name='c.cif')
    assert r.tier == 'EXPUNGE', (r.code, r.evidence)
    r = run(tmp_path, spinel(a, u, ions, 'd'), name='d.cif')
    assert r.tier != 'EXPUNGE', (r.code, r.evidence)


def test_a_misprinted_corundum_is_expunged(tmp_path):
    # Al2O3, z(Al) 0.352: at 0.322 two aluminium atoms are 1.87 A apart
    def al2o3(z):
        return cif('cor', (4.759, 4.759, 12.991, 90, 90, 120), 'R -3 c:H',
                   [('Al1', 'Al3+', 0, 0, z, 1), ('O1', 'O2-', 0.306, 0, 0.25, 1)],
                   [('Al3+', 3), ('O2-', -2)])
    assert run(tmp_path, al2o3(0.322), name='x.cif').tier == 'EXPUNGE'
    assert run(tmp_path, al2o3(0.352), name='y.cif').tier == 'ACCEPT'


def test_a_sulfide_in_a_cell_far_too_small_is_expunged(tmp_path):
    # PbS in 16% of its volume: each S has twelve at the length of an S-S bond
    r = run(tmp_path, cif('pbs', (3.2,) * 3 + (90,) * 3, 'F m -3 m',
                          [('Pb1', 'Pb2+', 0, 0, 0, 1), ('S1', 'S2-', 0.5, 0.5, 0.5, 1)],
                          [('Pb2+', 2), ('S2-', -2)]))
    assert r.tier == 'EXPUNGE', (r.code, r.evidence)


def test_heat_does_not_excuse_a_cell_of_half_the_volume(tmp_path):
    def mgo(tag):
        t = cif('mgo', (3.30,) * 3 + (90,) * 3, 'F m -3 m',
                [('Mg1', 'Mg2+', 0, 0, 0, 1), ('O1', 'O2-', 0.5, 0.5, 0.5, 1)],
                [('Mg2+', 2), ('O2-', -2)])
        return t.replace('_cell_length_a', tag + '\n_cell_length_a', 1)
    r = run(tmp_path, mgo('_diffrn_ambient_temperature 1000'), name='hot.cif')
    assert (r.tier, r.code) == ('EXPUNGE', 'G6'), (r.code, r.evidence)
    r = run(tmp_path, mgo('_diffrn_ambient_pressure 135000000'), name='press.cif')
    assert r.tier != 'EXPUNGE', (r.code, r.evidence)


def test_a_sulfate_whose_sulfur_is_written_as_a_sulfide_is_flagged(tmp_path):
    q = round(1.47 / 3 ** 0.5 / 7.0, 5)
    sites = [('Ba1', 'Ba2+', 0.5, 0.5, 0, 1), ('S1', 'S2-', 0.5, 0.5, 0.5, 1)]
    sites += [(f'O{k}', 'O2-', 0.5 + x * q, 0.5 + y * q, 0.5 + z * q, 1) for k, (x, y, z) in
              enumerate(((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)), 1)]
    r = run(tmp_path, cif('so4', (7.0,) * 3 + (90,) * 3, 'P 1', sites,
                          [('Ba2+', 2), ('S2-', -2), ('O2-', -2)]))
    assert r.tier not in ('EXPUNGE', 'ACCEPT'), (r.code, r.evidence)


def test_a_vanadyl_written_as_v3_is_flagged_not_expunged():
    row = {'element': 'V', 'valence': 3, 'cn': 6, 'ligand_types': 'O', 'coords': '(0, 0, 0)',
           'min_bond_length': 1.60, 'min_bond_together': 1.60, 'min_bond_together_to': 'O',
           'bl_ratio_min': 0.849, 'bl_expected_min': 1.885, 'bl_n_polyhedra': 100, 'bl_tier': 1,
           'bvs': 3.2, 'cn_shannon_min': 6, 'is_dominant_species': True}
    code, reason, ev = E.classify_site(row, {'gii_recommended_value': 0.2})
    assert (code, reason) == ('M8', 'contact_short_of_measured'), (code, ev)


@pytest.mark.parametrize('occ, tier', [(0.62, 'EXPUNGE'), (0.40, 'FLAG')])
def test_the_atoms_of_one_split_position_are_totalled(tmp_path, occ, tier):
    # three Ti 0.3 A apart: 1.86 atoms where one fits. At 0.40 each the pairs
    # can be filled one at a time, and nothing here condemns
    a = 8.0
    o = [(0.75, .5, .5), (0.25, .5, .5), (.5, 0.75, .5), (.5, 0.25, .5), (.5, .5, 0.75), (.5, .5, 0.25)]
    sites = [(f'Ti{k}', 'Ti4+', 0.5 + x / a, 0.5 + y / a, 0.5, occ)
             for k, (x, y) in enumerate(((0.17, 0), (-0.09, 0.15), (-0.09, -0.15)), 1)]
    sites += [(f'O{k}', 'O2-', *p, 1) for k, p in enumerate(o, 1)] + [('Ba1', 'Ba2+', 0, 0, 0, 1)]
    r = run(tmp_path, cif('ti3', (a,) * 3 + (90,) * 3, 'P 1', sites,
                          [('Ti4+', 4), ('Ba2+', 2), ('O2-', -2)]))
    if tier == 'EXPUNGE':
        assert (r.tier, r.code) == ('EXPUNGE', 'G5'), (r.code, r.evidence)
    else:
        assert r.tier != 'EXPUNGE', (r.code, r.evidence)


def test_an_unknown_shortest_contact_is_judged_on_the_one_there_is():
    # rows of an older table beside newer ones: NaN is not "never together"
    row = {'element': 'K', 'valence': 1, 'cn': 7, 'ligand_types': 'O', 'coords': '(0, 0, 0)',
           'min_bond_length': 1.0, 'contact_above_floor': False,
           'min_bond_together': float('nan'), 'min_bond_together_to': float('nan')}
    assert E.classify_site(row, {})[0] == 'G1'
    assert E.classify_site(dict(row, min_bond_together_to='never'), {})[0] != 'G1'
