"""#120: guests, near misses and bonds shorter than any measured. The
structures are constructed unless a COD number is given."""
import math

import pytest

import eir
from test_reading import MG, OX, cif, mgo, run

E = eir.engine


# ---- guests: water and loose ions around a compound --------------------------
def hydrate(extra, a=9.0, p_o=1.54, water=True):
    """An AlPO4-like pair of tetrahedra sharing O1, in an open cell, with a
    water that touches nothing."""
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
    if water:
        s.append(('O20', 'O2-', 0.10, 0.55, 0.12, 1))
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


def test_a_lone_water_in_a_clash_is_no_sign_of_a_hydrate(tmp_path):
    # no hydrogen in the file, and nothing else that passes for water
    pair = [W1, beyond(W1, 1.90, 'O12', 'O2-')]
    r = run(tmp_path, hydrate(pair, water=False), name='a.cif')
    assert (r.tier, r.code) == ('EXPUNGE', 'G2'), (r.code, r.evidence)
    # hydrogen in the formula says there is water
    t = hydrate(pair, water=False).replace('_cell_length_a', "_chemical_formula_sum 'Al H4 O9 P'\n_cell_length_a", 1)
    r = run(tmp_path, t, name='b.cif')
    assert (r.tier, r.reason) == ('FLAG', 'guest_contact'), (r.code, r.evidence)


def test_two_potassiums_beside_water_are_flagged_and_without_it_are_not(tmp_path):
    k = [('K1', 'K1+', 0.10, 0.10, 0.10, 1), ('K2', 'K1+', 0.10 + 1.6 / 9, 0.10, 0.10, 1)]
    water = ('O11', 'O2-', 0.10, 0.10, 0.10 + 2.8 / 9, 1)
    r = run(tmp_path, hydrate(k + [water]), name='a.cif')
    assert r.tier == 'FLAG' and 'K1-K2 1.600 A' in str(r.structure['near_contact']), (r.code, r.evidence)
    r = run(tmp_path, hydrate(k, water=False), name='b.cif')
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


# Sound structures with one atom moved, from an independent check of #120. The
# moved oxygen has no bond where it lands, so it looks like a water.
R90 = (90, 90, 90)
K2SO4 = [('K1', 'K1+', .6745, .4107, .25, 1), ('K2', 'K1+', .9888, .7082, .25, 1),
         ('S1', 'S6+', .2331, .4196, .25, 1), ('O1', 'O2-', .0377, .4159, .25, 1),
         ('O2', 'O2-', .42793, .73726, .25, 1), ('O3', 'O2-', .3012, .3521, .0417, 1)]
GYPSUM = [('Ca1', 'Ca2+', .5, .0797, .25, 1), ('S1', 'S6+', 0, .0773, .75, 1),
          ('O1', 'O2-', .3796, .2150, .4588, 1), ('O2', 'O2-', .7582, .0222, .6671, 1),
          ('Ow', 'O2-', .3796, .1824, .4588, 1)]
K2UO4 = [('K1', 'K1+', 0, 0, .4863, 1), ('U1', 'U6+', 0, 0, 0, 1),
         ('O1', 'O2-', 0, .5, 0, 1), ('O2', 'O2-', 0, 0, .145, 1)]
MOVED = {
    # O2 of the sulfate 0.71 A from K2, 3 O left on S
    'K2SO4': ((7.476, 10.071, 5.763) + R90, 'P n a m', K2SO4, [('K1+', 1), ('S6+', 6)]),
    # O1 of the sulfate 0.50 A from the water, 2 O left on S
    'gypsum': ((6.284, 15.2, 6.523, 90, 127.41, 90), 'C 1 2/c 1', GYPSUM, [('Ca2+', 2), ('S6+', 6)]),
    # the potassiums 0.36 A apart; the uranyl oxygens are no waters
    'K2UO4': ((4.335, 4.335, 13.13) + R90, 'I 4/m m m', K2UO4, [('K1+', 1), ('U6+', 6)]),
    # the nitrate's oxygen gone from its nitrogen
    'NaNO3': ((5.07, 5.07, 16.82, 90, 90, 120), 'R -3 c',
              [('Na1', 'Na1+', 0, 0, 0, 1), ('N1', 'N5+', 0, 0, .25, 1), ('O1', 'O2-', .494, 0, .25, 1)],
              [('Na1+', 1), ('N5+', 5)]),
    # O2 of the chromate 0.35 A from K2: CrO3 is not short of valence for Cr(3+)
    'K2CrO4': ((7.663, 10.391, 5.919) + R90, 'P n a m',
               [('K1', 'K1+', .6655, .4140, .25, 1), ('K2', 'K1+', .9895, .6995, .25, 1),
                ('Cr1', 'Cr6+', .2292, .4207, .25, 1), ('O1', 'O2-', .0145, .4207, .25, 1),
                ('O2', 'O2-', .9895, .7332, .25, 1), ('O3', 'O2-', .3009, .3461, .0232, 1)],
               [('K1+', 1), ('Cr6+', 6)]),
    # sanidine, Si and Al sharing the tetrahedra, OA2 0.37 A from the potassium
    'sanidine': ((8.539, 13.015, 7.179, 90, 115.99, 90), 'C 1 2/m 1',
                 [('K1', 'K1+', .2840, 0, .1373, 1), ('Si1', 'Si4+', .0097, .1850, .2233, .75),
                  ('Al1', 'Al3+', .0097, .1850, .2233, .25), ('Si2', 'Si4+', .7089, .1178, .3444, .75),
                  ('Al2', 'Al3+', .7089, .1178, .3444, .25), ('OA1', 'O2-', 0, .1459, 0, 1),
                  ('OA2', 'O2-', .3300, 0, .1500, 1), ('OB', 'O2-', .8273, .1469, .2253, 1),
                  ('OC', 'O2-', .0347, .3100, .2579, 1), ('OD', 'O2-', .1793, .1269, .4024, 1)],
                 [('K1+', 1), ('Si4+', 4), ('Al3+', 3)])}


@pytest.mark.parametrize('name, charges', [(n, c) for n in MOVED for c in (True, False)])
def test_a_misplaced_atom_of_the_compound_is_no_guest(tmp_path, name, charges):
    cell, sg, s, q = MOVED[name]
    t = cif('m', cell, sg, s, q + [('O2-', -2)])
    if not charges:
        t = cif('m', cell, sg, [(n, e.rstrip('+-0123456789'), *x) for n, e, *x in s])
    r = run(tmp_path, t, name=name + '.cif')
    assert r.tier == 'EXPUNGE', (r.code, r.evidence)


def test_an_octahedron_that_has_lost_a_ligand_is_seen(tmp_path):
    # KTaO3 doubled along c, one oxygen of it 0.2 A from a potassium
    a, s = 3.989, []
    for k in (0, 1):
        z = k / 2
        s += [(f'K{k}', 'K1+', .5, .5, z + .25, 1), (f'Ta{k}', 'Ta5+', 0, 0, z, 1)]
        s += [(f'O{k}{i}', 'O2-', *p, 1) for i, p in enumerate(((.5, 0, z), (0, .5, z), (0, 0, z + .25)))]
    q = [('K1+', 1), ('Ta5+', 5), ('O2-', -2)]
    good = run(tmp_path, cif('kt', (a, a, 2 * a) + R90, 'P 1', s, q), name='a.cif')
    assert good.tier.startswith('ACCEPT'), (good.code, good.evidence)
    s[2] = ('O00', 'O2-', .5, .5, round(.25 + 0.2 / (2 * a), 5), 1)
    r = run(tmp_path, cif('kt', (a, a, 2 * a) + R90, 'P 1', s, q), name='b.cif')
    assert r.tier == 'EXPUNGE', (r.code, r.evidence)


@pytest.mark.parametrize('el, q, d', [('I', 5, 1.81), ('Se', 4, 1.70), ('N', 3, 1.25), ('S', 6, 1.47)])
def test_a_lone_pair_is_no_missing_ligand(tmp_path, el, q, d):
    # an iodate, a selenite, a nitrite and a sulfate, each with two waters
    # 1.9 A apart
    a, x = 9.0, d / 9.0
    n = {'I': 3, 'Se': 3, 'N': 2, 'S': 4}[el]
    dirs = {2: ((.888, 0, -.46), (-.888, 0, -.46)), 4: ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)),
            3: ((.92, 0, -.38), (-.46, .80, -.38), (-.46, -.80, -.38))}[n]
    s = [('X1', f'{el}{q}+', .5, .5, .5, 1), ('K1', 'K1+', .5, .5, .95, 1)]
    for k, v in enumerate(dirs, 1):
        m = math.sqrt(sum(c * c for c in v))
        s.append((f'O{k}', 'O2-', *(round(.5 + x * c / m, 5) for c in v), 1))
    s += [('O8', 'O2-', .05, .05, .05, 1), ('O9', 'O2-', round(.05 + 1.9 / a, 5), .05, .05, 1),
          ('O10', 'O2-', .05, .5, .05, 1)]
    r = run(tmp_path, cif('lp', (a,) * 3 + R90, 'P 1', s, [(f'{el}{q}+', q), ('K1+', 1), ('O2-', -2)]))
    assert (r.tier, r.reason) == ('FLAG', 'guest_contact'), (r.code, r.evidence)


@pytest.mark.parametrize('d', [0.9, 1.6, 1.9])
def test_an_ammonium_on_a_water_is_a_guest_on_a_guest(tmp_path, d):
    n = ('N1', 'N3-', round(0.10 + d / 9.0, 5), 0.10, 0.10, 1)
    r = run(tmp_path, hydrate([W1, n]).replace('K1+ 1\n', 'N3- -3\n'))
    assert r.tier in ('FLAG', 'NOT_ASSESSED') and 'guests' in str(r.structure['near_contact_ions']), (r.code, r.evidence)


def test_sound_gypsum_is_accepted(tmp_path):
    cell, sg, s, q = MOVED['gypsum']
    sound = [x if x[0] != 'O1' else ('O1', 'O2-', .9632, .1319, .5505, 1) for x in s]
    r = run(tmp_path, cif('g', cell, sg, sound, q + [('O2-', -2)]), name='g.cif')
    assert r.tier.startswith('ACCEPT'), (r.code, r.evidence)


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


@pytest.mark.parametrize('d', [1.0, 0.6])
def test_a_neighbour_too_close_to_both_species_meets_both(tmp_path, d):
    # Mo 0.8 beside Cs 0.45 and O 0.45: 1.70 of three atoms, one at a time
    t = shared(0.45, 0.45).replace('0.65 0.5 0.5 0.5', '0.65 0.5 0.5 0.8')
    assert '0.5 0.8' in t
    t = t.replace('0.835 ', f'{0.65 + d / 10.32:.5f} ')
    r = run(tmp_path, t)
    assert r.tier == 'EXPUNGE', (r.code, r.evidence)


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


def test_a_hydrogen_off_its_axis_is_not_an_atom_off_its_position(tmp_path):
    # Ca(OH)2 with H at 0.3346, 0.6667 for 1/3, 2/3
    r = run(tmp_path, cif('caoh', (3.589, 3.589, 4.911, 90, 90, 120), 'P -3 m 1',
                          [('Ca1', 'Ca2+', 0, 0, 0, 1), ('O1', 'O2-', '0.33333', '0.66667', .2341, 1),
                           ('H1', 'H1+', .3346, .6667, .4248, 1)], [('Ca2+', 2), ('O2-', -2), ('H1+', 1)]))
    assert r.tier.startswith('ACCEPT'), (r.code, r.evidence)


# ---- 2.10 to 2.20 A between two oxygens ---------------------------------------
@pytest.mark.parametrize('el', ['U', 'Pu', 'Th'])
def test_a_short_pair_in_a_cell_too_small_is_condemned(tmp_path, el):
    # a = 4.30 A for 5.4 to 5.6: O-O 2.15 A, and four times the valence on each cation
    r = run(tmp_path, cif('mo2', (4.3,) * 3 + R90, 'F m -3 m',
                          [('M1', f'{el}4+', 0, 0, 0, 1), ('O1', 'O2-', .25, .25, .25, 1)],
                          [(f'{el}4+', 4), ('O2-', -2)]))
    assert r.tier == 'EXPUNGE', (r.code, r.evidence)


@pytest.mark.parametrize('x, tier', [(0.423, 'EXPUNGE'), (0.332, 'ACCEPT')])
def test_a_pyrochlore_in_the_wrong_setting_is_condemned(tmp_path, x, tier):
    # Pr2Zr2O7 with x(O1) for the setting that has Pr at the origin: O-O 2.17 A,
    # Pr with 2.5 times its valence and Zr with a third of it
    r = run(tmp_path, cif('pyr', (10.71,) * 3 + R90, 'F d -3 m :2',
                          [('Pr1', 'Pr3+', .5, .5, .5, 1), ('Zr1', 'Zr4+', 0, 0, 0, 1),
                           ('O1', 'O2-', x, .125, .125, 1), ('O2', 'O2-', .375, .375, .375, 1)],
                          [('Pr3+', 3), ('Zr4+', 4), ('O2-', -2)]))
    assert r.tier.startswith(tier), (r.code, r.evidence)


@pytest.mark.parametrize('el, q, d, m_o, tier', [
    ('Ti', 4, 2.15, 1.95, 'EXPUNGE'),               # 67 degrees, as in TbCrO3
    ('U', 6, 2.15, 2.45, 'FLAG')])                  # 52 degrees on a large one
def test_a_short_edge_on_a_small_cation_is_condemned(tmp_path, el, q, d, m_o, tier):
    r = run(tmp_path, side_on(el, q, d, m_o))
    assert r.tier == tier, (r.code, r.evidence)


def test_a_nitrogen_counts_towards_the_coordination(tmp_path):
    # the SF4N of COD 4104434: F-F 2.15 A at 89 degrees on S, which is out of
    # reach for four ligands and ordinary for five
    a, s, r2 = 9.0, 1.54, math.radians(88.5 / 2)
    x, y = s * math.cos(r2), s * math.sin(r2)
    lig = [('F1', 'F', x, y, 0), ('F2', 'F', x, -y, 0), ('F3', 'F', 0, 0, 1.56), ('F4', 'F', 0, 0, -1.56)]

    def cell(n):
        at = [('S1', 'S', 0, 0, 0)] + lig + ([('N1', 'N', -1.51, 0, 0)] if n else [])
        return cif('sf', (a,) * 3 + R90, 'P 1', [('Nb1', 'Nb', 0, 0, 0, 1)] + [
            (f'F{k}', 'F', *(round(c / a, 5) for c in p), 1) for k, p in enumerate(
                ((1.88, 0, 0), (-1.88, 0, 0), (0, 1.88, 0), (0, -1.88, 0), (0, 0, 1.88), (0, 0, -1.88)), 11)] + [
            (lab, el, *(round(.5 + c / a, 5) for c in p), 1) for lab, el, *p in at])
    assert run(tmp_path, cell(True), name='n.cif').tier != 'EXPUNGE'
    r = run(tmp_path, cell(False), name='f.cif')
    assert (r.tier, r.code) == ('EXPUNGE', 'G2'), (r.code, r.evidence)


def test_a_short_pair_that_no_small_cation_holds_is_flagged(tmp_path):
    r = run(tmp_path, hydrate([W1, beyond(W1, 2.15, 'O12', 'O2-')]))
    assert r.tier == 'FLAG' and 'O11-O12 2.150 A' in str(r.structure['near_contact']), (r.code, r.evidence)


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
    ('Ti', 4, 1.77, 'EXPUNGE'), ('Ti', 4, 1.10, 'EXPUNGE'), ('U', 6, 0.90, 'EXPUNGE')])
def test_a_stretched_peroxide_is_one_only_on_an_actinide(tmp_path, el, q, d, tier):
    r = run(tmp_path, side_on(el, q, d))
    assert (r.tier == 'EXPUNGE') is (tier == 'EXPUNGE'), (r.code, r.evidence)
    assert not r.tier.startswith('ACCEPT'), (r.code, r.evidence)


def test_a_fluorite_in_a_small_cell_holds_no_peroxide(tmp_path):
    # UO2 with a = 4.0 A for 5.47: each oxygen has six others at 2.00 A
    r = run(tmp_path, cif('uo2', (4.0,) * 3 + R90, 'F m -3 m',
                          [('U1', 'U4+', 0, 0, 0, 1), ('O1', 'O2-', .25, .25, .25, 1)],
                          [('U4+', 4), ('O2-', -2)]))
    assert r.tier == 'EXPUNGE', (r.code, r.evidence)


@pytest.mark.parametrize('d_f, read_as', [(2.45, 'anions at a bond length'), (2.10, None)])
def test_a_dioxygenyl_is_bonded_to_nothing_else(tmp_path, d_f, read_as):
    # O-O of 1.08 A in a fluoride, the nearest fluorine 2.45 A away as in
    # COD 1510147, or 2.10
    a = 9.0
    m = 1.88 / a
    s = [('Nb1', 'Nb', 0, 0, 0, 1)] + [(f'F{k}', 'F', *p, 1) for k, p in enumerate(
        ((m, 0, 0), (-m, 0, 0), (0, m, 0), (0, -m, 0), (0, 0, m), (0, 0, -m)), 1)]
    s += [('O1', 'O', .5, .5, .5, 1), ('O2', 'O', .5, round(.5 + 1.08 / a, 5), .5, 1),
          ('F7', 'F', .5, round(.5 - d_f / a, 5), .5, 1)]
    r = run(tmp_path, cif('o2', (a,) * 3 + R90, 'P 1', s))
    assert (r.tier == 'EXPUNGE') is (read_as is None), (r.code, r.evidence)
    assert read_as is None or r.structure['near_contact_ions'] == read_as


def test_a_dioxygenyl_on_a_fourfold_axis_is_one_too(tmp_path):
    # its other oxygen is one neighbour, however many operations give it
    m, z = 1.88 / 9.0, round(0.54 / 9.0, 5)
    s = [('Nb1', 'Nb', 0, 0, 0, 1), ('F1', 'F', m, 0, 0, 1), ('F2', 'F', 0, 0, m, 1), ('O1', 'O', .5, .5, .5 - z, 1)]
    r = run(tmp_path, cif('o2', (9.0,) * 3 + R90, 'P 4/m m m', s))
    assert r.structure['near_contact_ions'] == 'anions at a bond length', (r.code, r.structure['near_contact_ions'])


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
    # a vanadyl written V(3+) keeps its V=O of 1.60 A: V(5+) has 1.551
    assert E.shortest_measured('V', 'O') < 1.62 < E.shortest_measured('V', 'O', max)
    assert E.shortest_measured('Xx', 'O') is None


def test_an_element_measured_once_condemns_nothing(tmp_path):
    # KAmO2F2: americyl Am=O of 1.8 A; Gagne's one americium is Am(3+) at 2.47
    assert E.shortest_measured('Am', 'O') > 2.4
    assert E.shortest_measured('Am', 'O', sample=E.SHORTEST_OF_ALL_SAMPLE) is None
    assert E.shortest_measured('Rh', 'O', sample=E.SHORTEST_OF_ALL_SAMPLE) is not None
    a, z = 4.0, 1.80 / 13.0
    r = run(tmp_path, cif('am', (a, a, 13.0) + R90, 'I 4/m m m',
                          [('Am1', 'Am6+', 0, 0, 0, 1), ('O1', 'O2-', 0, 0, round(z, 5), 1),
                           ('O2', 'O2-', 0, .5, 0, 1), ('K1', 'K1+', 0, 0, .36, 1)],
                          [('Am6+', 6), ('K1+', 1), ('O2-', -2)]))
    assert r.reason != 'contact_below_any_measured', (r.code, r.evidence)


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


def test_a_coordinate_system_code_states_the_origin(tmp_path):
    out = {}
    for o in (1, 2):
        for code in (1, 2):
            t = anatase(o)
            k = t.index('_cell_length_a')
            r = run(tmp_path, t[:k] + f"_space_group_IT_coordinate_system_code '{code}'\n" + t[k:],
                    name=f'c{o}{code}.cif')
            out[o, code] = r
    # Eir reads origin 2: a file on it is read well whatever its code says
    assert all(out[2, c].tier.startswith('ACCEPT') or out[2, c].tier == 'FLAG' for c in (1, 2)), out
    # on origin 1 and saying so, it is not the file that is wrong
    assert (out[1, 1].tier, out[1, 1].code) == ('NOT_ASSESSED', 'R7'), out[1, 1].evidence
    assert 'gives origin 1 by its coordinate system code' in out[1, 1].evidence
    # on origin 1 and saying 2, it is
    assert out[1, 2].tier == 'EXPUNGE', (out[1, 2].code, out[1, 2].evidence)
