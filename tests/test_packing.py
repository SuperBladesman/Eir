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
    (('Ba', 2, 'Ba', 2), 2.38, 1.0, 2.40, 2.40),    # 0.55: never
    (('Ba', 2, 'Ba', 2), 2.38, 0.5, 2.40, 2.20),    # an average position
    (('B', 3, 'B', 3), 2.10, 1.0, 2.40, 2.05),
    (('Be', 2, 'Li', 1), 2.10, 1.0, 2.40, 2.05),
    (('Li', 1, 'Li', 1), 2.10, 1.0, 2.00, 2.00),
    (('B', 3, 'K', 1), 1.90, 1.0, 2.40, 2.40)])
def test_each_pair_of_cations_has_its_own_limits(pair, d, filled, usual, hard):
    assert (E.cation_floor(*pair), E.cation_hard_floor(*pair, d, filled)) == (usual, hard)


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
    # Nb-F 1.64 A is 0.74 of the covalent radii, against 1.88 A in NbF6(-)
    r = run(tmp_path, hexafluoride('Nb', 1.64))
    assert (r.tier, r.code) == ('EXPUNGE', 'G2'), (r.code, r.evidence)


def test_bifluoride_is_not_a_clash(tmp_path):
    r = run(tmp_path, cif('khf2', (5.67, 5.67, 6.81, 90, 90, 90), 'I 4/m c m',
                          [('K1', 'K1+', 0, 0, 0.25, 1), ('H1', 'H1+', 0, 0.5, 0, 1),
                           ('F1', 'F1-', 0.1416, 0.6416, 0, 1)],
                          [('K1+', 1), ('H1+', 1), ('F1-', -1)]))
    assert r.code != 'G2', r.evidence
    assert float(r.structure['polyanion_edge_min']) == pytest.approx(2.271, abs=0.01)


def interstitial(a):
    # SrO with a little Mn at (1/4, 1/4, 1/4), a*sqrt(3)/4 from the Sr
    return cif('sro', (a,) * 3 + (90,) * 3, 'F m -3 m',
               [('Sr1', 'Sr2+', 0, 0, 0, 0.9), ('O1', 'O2-', 0.5, 0.5, 0.5, 1),
                ('Mn1', 'Mn2+', 0.25, 0.25, 0.25, 0.2)],
               [('Sr2+', 2), ('Mn2+', 2), ('O2-', -2)])


def test_cations_between_the_two_limits_are_flagged(tmp_path):
    r = run(tmp_path, interstitial(5.20))
    assert (r.tier, r.code, r.reason) == ('FLAG', 'M16', 'cations_close'), (r.code, r.evidence)
    assert '2.252 A, limit 2.40 A' in r.evidence and 'filled' in r.evidence


def test_cations_below_the_hard_limit_are_expunged(tmp_path):
    r = run(tmp_path, interstitial(5.00))
    assert (r.tier, r.code) == ('EXPUNGE', 'G5'), (r.code, r.evidence)
    assert '2.165 A, floor 2.20 A' in r.evidence


def two_oxygens(d, occ):
    # two O positions d apart, with no small cation beside them
    return cif('oo', (6.0,) * 3 + (90,) * 3, 'P 1',
               [('Ba1', 'Ba2+', 0, 0, 0, 1), ('O1', 'O2-', 0.5, 0.5, 0.5 - d / 12, occ),
                ('O2', 'O2-', 0.5, 0.5, 0.5 + d / 12, occ)],
               [('Ba2+', 2), ('O2-', -2)])


@pytest.mark.parametrize('d, occ, near', [(2.25, 0.8, True), (2.25, 1.0, False),
                                          (2.10, 0.8, False)])
def test_anions_close_where_one_is_often_missing(tmp_path, d, occ, near):
    r = run(tmp_path, two_oxygens(d, occ))
    if near:
        assert r.code != 'G2', r.evidence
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
    """BeO4 with an O-Be-O angle of 84 degrees, on the axis through xy."""
    x, y = xy
    return cif('beo4', (5.0, 5.0, 6.0, 90, 90, 120), 'P 3',
               [('Be1', 'Be2+', x, y, 0.3, 1), ('O1', 'O2-', x, y, 0.57333, 1),
                ('O2', 'O2-', x + 0.2534, y, 0.126478, 1)],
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
    assert r.code not in ('G5', 'M16'), (r.code, r.evidence)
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
