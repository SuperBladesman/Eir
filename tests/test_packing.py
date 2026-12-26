"""The packing gates' limits (#106): what is usual, what is rare and what is
impossible. Every structure here is constructed; KHF2 is built to its known
F-F distance."""
import pytest

import eir
from test_reading import cif, run

E = eir.engine


@pytest.mark.parametrize('cn, angle, shared, want', [
    (6, 90, False, 2),      # AsF6(-)
    (6, 75, False, 1),      # rare where one cation has the edge
    (6, 71, False, 0),      # a perovskite with a shifted oxygen
    (6, 71, True, 2),       # ordinary where two share it (Pauling's third rule)
    (5, 74.2, True, 2),     # andalusite
    (4, 92, False, 0),      # a crushed phosphate
    (12, 60, True, 0),      # no small cation has twelve neighbours
])
def test_an_edge_is_judged_by_its_angle(cn, angle, shared, want):
    import math
    edge = 2 * 1.9 * math.sin(math.radians(angle / 2))
    assert E.polyhedron_edge(cn, 1.9, 1.9, edge, shared) == want


@pytest.mark.parametrize('pair, usual, hard', [
    (('Ti', 4, 'Ti', 4), 2.40, 2.20),
    (('B', 3, 'B', 3), 2.25, 2.05),
    (('Be', 2, 'Li', 1), 2.25, 2.05),
    (('Li', 1, 'Li', 1), 2.00, 2.00),
    (('B', 3, 'K', 1), 2.40, 2.20)])
def test_each_pair_of_cations_has_its_own_limits(pair, usual, hard):
    assert (E.cation_floor(*pair), E.cation_hard_floor(*pair)) == (usual, hard)


def hexafluoride(el, d):
    # NaMF6, rock salt of Na and MF6 octahedra with their axes along the cell
    a = 8.2
    return cif('mf6', (a,) * 3 + (90,) * 3, 'F m -3 m',
               [('Na1', 'Na1+', 0.5, 0.5, 0.5, 1), ('M1', f'{el}5+', 0, 0, 0, 1),
                ('F1', 'F1-', d / a, 0, 0, 1)],
               [('Na1+', 1), (f'{el}5+', 5), ('F1-', -1)])


def test_the_edge_of_a_hexafluoroarsenate_is_not_a_clash(tmp_path):
    # As-F 1.65 A, so F-F 2.333 A at 90 degrees
    r = run(tmp_path, hexafluoride('As', 1.65))
    assert r.code != 'G2', r.evidence
    assert float(r.structure['polyanion_edge_min']) == pytest.approx(2.333, abs=0.01)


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


def rutile(a, c, x):
    return cif('rut', (a, a, c, 90, 90, 90), 'P 42/m n m',
               [('Cr1', 'Cr4+', 0, 0, 0, 1), ('O1', 'O2-', x, x, 0, 1)],
               [('Cr4+', 4), ('O2-', -2)])


def test_an_ordinary_angle_does_not_clear_a_structure_whose_sums_fail(tmp_path):
    # stishovite's shape, with chromium where silicon was: Cr-O 1.76 to 1.81 A
    # and a shared edge of 2.29 A at 81 degrees
    r = run(tmp_path, rutile(4.1773, 2.6655, 0.3062))
    assert r.code != 'G2' and not r.tier.startswith('ACCEPT'), (r.code, r.evidence)
    assert 'O1-O1 2.290 A' in str(r.structure['polyhedron_edges'])


def test_an_edge_shorter_than_any_sound_one_is_rare_at_best():
    assert E.polyhedron_edge(6, 1.60, 1.60, 2.10, True) == 1
    assert E.polyhedron_edge(6, 1.45, 1.45, 1.95, True) == 0
