"""#120: guests, near misses and bonds shorter than any measured. The
structures are constructed unless a COD number is given."""
import math

import pytest

import eir
from test_reading import MG, OX, cif, mgo, run

E = eir.engine


# ---- guests: water and loose ions around a compound --------------------------
def hydrate(extra, a=9.0, p_o=1.54):
    """An AlPO4-like pair of tetrahedra sharing O1, in an open cell."""
    h, t = 0.5, p_o / a / math.sqrt(3)
    al = 1.74 / a / math.sqrt(3)
    q = (h + t, h + t, h + t)                        # O1, between P and Al
    c = tuple(x + al for x in q)
    s = [('P1', 'P5+', h, h, h, 1), ('O1', 'O2-', *q, 1),
         ('O2', 'O2-', h + t, h - t, h - t, 1), ('O3', 'O2-', h - t, h + t, h - t, 1),
         ('O4', 'O2-', h - t, h - t, h + t, 1), ('Al1', 'Al3+', *c, 1),
         ('O5', 'O2-', c[0] + al, c[1] - al, c[2] + al, 1),
         ('O6', 'O2-', c[0] - al, c[1] + al, c[2] + al, 1),
         ('O7', 'O2-', c[0] + al, c[1] + al, c[2] - al, 1)]
    s = [(n, e, *(round(v, 5) for v in (x, y, z)), o) for n, e, x, y, z, o in s + extra]
    return cif('hyd', (a,) * 3 + (90,) * 3, 'P 1', s,
               [('P5+', 5), ('Al3+', 3), ('K1+', 1), ('O2-', -2)])


W1 = ('O11', 'O2-', 0.10, 0.10, 0.10, 1)             # a water, 5 A from the rest


def beyond(w, d, name, kind, occ=1):
    return (name, kind, w[2] + d / 9.0, w[3], w[4], occ)


@pytest.mark.parametrize('d', [1.90, 0.90])
def test_two_waters_too_close_are_flagged(tmp_path, d):
    r = run(tmp_path, hydrate([W1, beyond(W1, d, 'O12', 'O2-')]))
    assert (r.tier, r.code, r.reason) == ('FLAG', 'M16', 'guest_contact'), (r.code, r.evidence)
    assert f'O11-O12 {d:.3f} A' in r.evidence


@pytest.mark.parametrize('d', [1.40, 0.90])
def test_a_loose_potassium_on_a_water_is_flagged(tmp_path, d):
    # 0.90 A is under G1's 1.20 A
    r = run(tmp_path, hydrate([W1, beyond(W1, d, 'K1', 'K1+')]))
    assert r.tier == 'FLAG' and r.code in ('M16', 'M8'), (r.code, r.evidence)
    assert f'K1-O11 {d:.3f} A' in str(r.structure['near_contact'])


@pytest.mark.parametrize('el, q, occ, tier', [
    ('Ca', 2, 1, 'EXPUNGE'), ('Ca', 2, 0.6, 'FLAG'), ('Na', 1, 1, 'FLAG')])
def test_a_full_calcium_is_the_compounds_own(tmp_path, el, q, occ, tier):
    # 1.40 A from a water: Ca at 0.6 is a channel ion, a full one is not
    r = run(tmp_path, hydrate([W1, beyond(W1, 1.40, 'X1', f'{el}{q}+', occ)])
            .replace('K1+ 1\n', f'{el}{q}+ {q}\n'))
    assert (r.tier == 'EXPUNGE') is (tier == 'EXPUNGE'), (r.code, r.evidence)
    assert not r.tier.startswith('ACCEPT'), (r.code, r.evidence)


def test_an_ordinary_lithium_is_not_a_close_guest(tmp_path):
    # Li-O of 1.95 A is short for a lithium at CN 8, and right at CN 4
    r = run(tmp_path, hydrate([W1, beyond(W1, 1.95, 'Li1', 'Li1+')]).replace('K1+ 1\n', 'Li1+ 1\n'))
    assert r.reason != 'guest_contact', (r.code, r.evidence)
    assert 'guests' not in str(r.structure['near_contact_ions'])


def test_two_potassiums_beside_water_are_flagged_and_without_it_are_not(tmp_path):
    k = [('K1', 'K1+', 0.10, 0.10, 0.10, 1), ('K2', 'K1+', 0.10 + 1.6 / 9, 0.10, 0.10, 1)]
    water = ('O11', 'O2-', 0.10, 0.10, 0.10 + 2.8 / 9, 1)
    r = run(tmp_path, hydrate(k + [water]), name='a.cif')
    assert r.tier == 'FLAG' and 'K1-K2 1.600 A' in str(r.structure['near_contact']), (r.code, r.evidence)
    r = run(tmp_path, hydrate(k), name='b.cif')
    assert (r.tier, r.code) == ('EXPUNGE', 'G5'), (r.code, r.evidence)


def test_an_oxygen_of_the_compound_is_no_guest(tmp_path):
    # O8 completes nothing: it sits 1.0 A from the phosphorus, and on the
    # other side 1.9 A from an oxygen of the phosphate
    r = run(tmp_path, hydrate([W1, ('O8', 'O2-', 0.5 - 1.0 / 9, 0.5, 0.5, 1)]))
    assert r.tier == 'EXPUNGE', (r.code, r.evidence)


def test_two_oxygens_on_one_phosphorus_still_clash(tmp_path):
    # a fifth oxygen at a bond's length from P, 1.78 A from three others
    o8 = ('O8', 'O2-', *(0.5 - 1.54 / 9 / math.sqrt(3) for _ in range(3)), 1)
    r = run(tmp_path, hydrate([W1, o8]))
    assert (r.tier, r.code) == ('EXPUNGE', 'G2'), (r.code, r.evidence)


def test_an_oxide_has_no_guests(tmp_path):
    # BaO in a cell of 4.0 A for 5.54 A: nothing but a charge holds its oxygen,
    # with all the valence an oxide needs
    r = run(tmp_path, cif('bao', (4.0,) * 3 + (90,) * 3, 'F m -3 m',
                          [('Ba1', 'Ba2+', 0, 0, 0, 1), ('O1', 'O2-', 0.5, 0.5, 0.5, 1)],
                          [('Ba2+', 2), ('O2-', -2)]))
    assert r.tier == 'EXPUNGE', (r.code, r.evidence)


def test_a_crystal_of_guests_alone_is_not_excused(tmp_path):
    # K and five waters, two of them 1.8 A apart, and no compound
    s = [('K1', 'K1+', .5, .5, .5, 1), ('O1', 'O2-', .81, .5, .5, 1), ('O2', 'O2-', .19, .5, .5, 1),
         ('O3', 'O2-', .5, .81, .5, 1), ('O4', 'O2-', .5, .19, .5, 1), ('O5', 'O2-', .5, .5, .81, 1),
         ('O6', 'O2-', .68, .5, .81, 1)]
    r = run(tmp_path, cif('kw', (10.0,) * 3 + (90,) * 3, 'P 1', s, [('K1+', 1), ('O2-', -2)]))
    assert (r.tier, r.code) == ('EXPUNGE', 'G2'), (r.code, r.evidence)


# ---- a position two species share --------------------------------------------
def shared(cs, o):
    # Mo at 0.5, 1.91 A from a position that Cs and O fill between them (after
    # COD 1001806), in SrO
    return cif('sh', (5.16 * 2, 5.16, 5.16, 90, 90, 90), 'P 1',
               [('Sr1', 'Sr2+', 0, 0, 0, 1), ('O1', 'O2-', 0.25, 0, 0, 1),
                ('Sr2', 'Sr2+', 0.25, 0.5, 0, 1), ('O2', 'O2-', 0, 0.5, 0, 1),
                ('Mo1', 'Mo6+', 0.65, 0.5, 0.5, 0.5), ('Cs1', 'Cs1+', 0.835, 0.5, 0.5, cs),
                ('O9', 'O2-', 0.835, 0.5, 0.5, o)],
               [('Sr2+', 2), ('Mo6+', 6), ('Cs1+', 1), ('O2-', -2)])


def test_a_neighbour_can_be_there_with_the_other_species(tmp_path):
    r = run(tmp_path, shared(0.5, 0.5), name='a.cif')
    assert r.code != 'G5', r.evidence
    r = run(tmp_path, shared(1.0, 0.0), name='b.cif')
    assert (r.tier, r.code) == ('EXPUNGE', 'G5'), (r.code, r.evidence)


# ---- an atom just off its special position -----------------------------------
@pytest.mark.parametrize('off, tier', [(0.015, 'FLAG'), (0.30, 'EXPUNGE')])
def test_an_atom_off_its_mirror_by_a_hair_is_one_atom(tmp_path, off, tier):
    # SnO2 with its oxygen `off` A from the mirror at z = 0
    r = run(tmp_path, cif('sno2', (4.7374, 4.7374, 3.1864, 90, 90, 90), 'P 42/m n m',
                          [('Sn1', 'Sn4+', 0, 0, 0, 1),
                           ('O1', 'O2-', 0.3056, 0.3056, round(off / 3.1864, 5), 0.95)],
                          [('Sn4+', 4), ('O2-', -2)]))
    assert r.tier == tier, (r.code, r.evidence)
    assert tier == 'EXPUNGE' or (r.code == 'M12' and 'O1-O1 0.030 A' in r.evidence), (r.code, r.evidence)


# ---- bonds the windows missed ------------------------------------------------
def side_on(el, q, d, m_o=2.32):
    """A metal with two oxygens d apart, both m_o from it, and four others."""
    a, h = 9.0, math.sqrt(m_o ** 2 - (d / 2) ** 2)
    xyz = [(h, d / 2, 0), (h, -d / 2, 0), (0, 0, 1.80), (0, 0, -1.80), (-1.7, 1.6, 0), (-1.7, -1.6, 0)]
    s = [('M1', f'{el}{q}+', .5, .5, .5, 1), ('Ba1', 'Ba2+', 0, 0, 0, 1), ('Ba2', 'Ba2+', 0, .5, .1, 1)]
    s += [(f'O{k}', 'O2-', *(round(.5 + v / a, 5) for v in p), 1) for k, p in enumerate(xyz, 1)]
    return cif('so', (a,) * 3 + (90,) * 3, 'P 1', s, [(f'{el}{q}+', q), ('Ba2+', 2), ('O2-', -2)])


@pytest.mark.parametrize('el, q, d, tier', [
    ('U', 6, 1.77, 'FLAG'), ('U', 6, 1.97, 'FLAG'), ('U', 6, 2.05, 'EXPUNGE'),
    ('Ti', 4, 1.77, 'EXPUNGE'), ('U', 6, 0.90, 'EXPUNGE')])
def test_a_stretched_peroxide_is_one_only_on_an_actinide(tmp_path, el, q, d, tier):
    r = run(tmp_path, side_on(el, q, d))
    assert (r.tier == 'EXPUNGE') is (tier == 'EXPUNGE'), (r.code, r.evidence)
    assert not r.tier.startswith('ACCEPT'), (r.code, r.evidence)


def nitrosonium(d, extra=()):
    """NO+ with N-O of d, beside an NbF6-like anion of NaMF6."""
    a, m = 8.6, 1.88 / 8.6
    s = [('Nb1', 'Nb5+', 0, 0, 0, 1)]
    s += [(f'F{k}', 'F1-', *p, 1) for k, p in enumerate(
        ((m, 0, 0), (-m, 0, 0), (0, m, 0), (0, -m, 0), (0, 0, m), (0, 0, -m)), 1)]
    s += [('N1', 'N3+', .5, .5, .5, 1), ('O1', 'O2-', .5, .5, round(.5 + d / a, 5), 1), *extra]
    return cif('no', (a,) * 3 + (90,) * 3, 'P 1', s,
               [('Nb5+', 5), ('N3+', 3), ('F1-', -1), ('O2-', -2)])


def test_a_nitrosonium_ion_refined_short_is_flagged(tmp_path):
    r = run(tmp_path, nitrosonium(0.96))
    assert r.tier != 'EXPUNGE' and not r.tier.startswith('ACCEPT'), (r.code, r.evidence)
    assert 'N1-O1 0.960 A' in str(r.structure['near_contact'])
    assert 'nitrosonium' in str(r.structure['near_contact_ions'])


def test_a_nitrate_oxygen_that_close_is_not_a_nitrosonium(tmp_path):
    more = [('O2', 'O2-', round(.5 + 1.25 / 8.6, 5), .5, .5, 1)]
    r = run(tmp_path, nitrosonium(0.96, more))
    assert (r.tier, r.code) == ('EXPUNGE', 'G1'), (r.code, r.evidence)


def test_an_iodate_with_no_charges_has_longer_bonds_too(tmp_path):
    # after COD 4334722: IO3 at 1.80 to 1.86 A and a fourth oxygen at 2.25
    a = 8.0
    o = [(1.80, 0, 0), (0, 1.85, 0), (0, 0, 1.86), (-2.25, 0, 0)]
    s = [('I1', 'I', .5, .5, .5, 1), ('Zn1', 'Zn', 0, 0, 0, 1)]
    s += [(f'O{k}', 'O', *(round(.5 + v / a, 5) for v in p), 1) for k, p in enumerate(o, 1)]
    s += [('O5', 'O', round(2.0 / a, 5), 0, 0, 1), ('O6', 'O', 0, round(2.0 / a, 5), 0, 1)]
    r = run(tmp_path, cif('io', (a,) * 3 + (90,) * 3, 'P 1', s))
    assert r.tier != 'EXPUNGE' and not r.tier.startswith('ACCEPT'), (r.code, r.evidence)
    assert not float(r.structure['anion_anion_min']) < 2.35, r.structure['anion_anion_min']
    assert 'I1-O1 1.800 A' in str(r.structure['covalent_contact'])


# ---- shorter than any bond measured ------------------------------------------
def corundum(shift):
    """Ga2O3 as COD 1010583 has it (Zachariasen, 1928), moved along the
    threefold axis. At 0 its coordinates are those of an origin on 32, read
    with the origin on -3."""
    w, u = 0.10 + shift, -0.30 + shift
    o = (u, round(0.5 - u, 4), 0.25)
    return cif('ga2o3', (5.31, 5.31, 5.31, 55.6, 55.6, 55.6), 'R -3 c :R',
               [('Ga1', 'Ga3+', w, w, w, 1), ('O1', 'O2-', *o, 1)],
               [('Ga3+', 3), ('O2-', -2)])


def test_a_bond_shorter_than_any_measured_is_condemned(tmp_path):
    # three Ga-O of 1.47 A and three of 2.86; Gagne has no gallium at CN 3
    r = run(tmp_path, corundum(0))
    assert (r.tier, r.code, r.reason) == (
        'EXPUNGE', 'G6', 'contact_below_any_measured'), (r.code, r.evidence)
    assert 'Ga-O 1.468' in r.evidence and '1.771 A, the shortest measured' in r.evidence
    # and 1.96 and 2.00 A on the right origin
    r = run(tmp_path, corundum(0.25), name='b.cif')
    assert r.tier.startswith('ACCEPT') or r.tier == 'FLAG', (r.code, r.evidence)


def test_the_element_is_judged_not_the_valence(tmp_path):
    # a vanadyl written V(3+) keeps its V=O of 1.60 A: V(5+) has 1.57
    assert E.shortest_measured('V', 'O') < 1.62 < E.shortest_measured('V', 'O', max)
    assert E.shortest_measured('Xx', 'O') is None


# ---- shifts ------------------------------------------------------------------
@pytest.mark.parametrize('before, after, gb, ga, want', [
    (4, 2, 0.9473, 1.4464, 'NOT supported'),        # COD 7218127, a sound nitrate
    (4, 2, 0.9473, 0.60, 'partially supported'),
    (2, 0, 0.21, 0.42, 'strongly supported'),       # CaTiO3, ICSD 209078
    (2, 0, 0.047, 1.522, 'NOT supported'),          # Ag2TeO3, #110
    (1, 2, 0.5, 0.1, 'NOT supported'), (0, 0, 0.5, 0.1, 'not diagnostic'),
    (2, 1, None, 0.4, 'partially supported'), (2, 1, 0.4, None, 'inconclusive')])
def test_a_shift_that_worsens_the_sums_explains_nothing(before, after, gb, ga, want):
    assert E.shift_verdict(before, after, gb, ga) == want


# ---- #119: an origin the file does not state ---------------------------------
def anatase(origin, z=0.2081):
    """TiO2 anatase written for one origin (:1 has Ti at 0, 0, 0)."""
    ti, o = (((0, 0, 0), (0, 0, z)) if origin == 1
             else ((0, 0.25, 0.375), (0, 0.25, 0.375 + z)))
    return cif('ana', (3.7842, 3.7842, 9.5146, 90, 90, 90), 'I 41/a m d',
               [('Ti1', 'Ti4+', *ti, 1), ('O1', 'O2-', *(round(x, 4) for x in o), 1)],
               [('Ti4+', 4), ('O2-', -2)])


def test_an_origin_the_file_leaves_out_is_not_held_against_it(tmp_path):
    good = [run(tmp_path, anatase(o), name=f'o{o}.cif') for o in (1, 2)]
    read_ok = [r for r in good if r.tier.startswith('ACCEPT') or r.tier == 'FLAG']
    other = [r for r in good if r not in read_ok]
    assert len(read_ok) == 1 and len(other) == 1, [(r.tier, r.code, r.evidence) for r in good]
    assert (other[0].tier, other[0].code) == ('NOT_ASSESSED', 'R7'), (other[0].code, other[0].evidence)
    assert 'has two origins' in other[0].evidence


def test_a_stated_origin_is_taken_at_its_word(tmp_path):
    texts = [anatase(o).replace("'I 41/a m d'", f"'I 41/a m d :{3 - o}'") for o in (1, 2)]
    tiers = [run(tmp_path, t, name=f's{k}.cif').tier for k, t in enumerate(texts)]
    assert tiers == ['EXPUNGE', 'EXPUNGE'], tiers
