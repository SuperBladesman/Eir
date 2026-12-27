"""Where a structure's valences come from (#67).

A pair with no bond valence parameters is NOT_ASSESSED (R1) however the file
is written, and a valence nobody stated can flag but never certify (M15).
"""
import pytest

import eir

ROCKSALT = {'RaO': ('Ra', 2, 5.40), 'MnO': ('Mn', 2, 4.445),
            # cells far too small: Mn-O 1.72 A, Mg-O 1.71 A
            'MnO small': ('Mn', 2, 3.44), 'MgO small': ('Mg', 2, 3.42)}


def rocksalt(name, mode, formula=False):
    m, q, a = ROCKSALT[name]
    if mode == 'stated':
        tm, tx, loop = f'{m}{q}+', 'O2-', [f'{m}{q}+ {q}', 'O2- -2']
    elif mode == 'zero':
        tm, tx, loop = f'{m}0+', 'O0+', [f'{m}0+ 0', 'O0+ 0']
    else:
        tm, tx, loop = m, 'O', []
    s = [f'data_{m}O'] + [f'_cell_length_{x} {a}' for x in 'abc'] + [
        f'_cell_angle_{x} 90' for x in ('alpha', 'beta', 'gamma')]
    if formula:
        s.append(f"_chemical_formula_sum '{m} O'")
    s.append("_symmetry_space_group_name_H-M 'F m -3 m'")
    if loop:
        s += ['loop_', '_atom_type_symbol', '_atom_type_oxidation_number'] + loop
    s += ['loop_', '_atom_site_label', '_atom_site_type_symbol',
          '_atom_site_fract_x', '_atom_site_fract_y', '_atom_site_fract_z',
          '_atom_site_occupancy',
          f'{m}1 {tm} 0 0 0 1', f'O1 {tx} 0.5 0.5 0.5 1']
    return '\n'.join(s) + '\n'


def gei2(stated=False, formula=False):
    t, x = ('Ge2+', 'I1-') if stated else ('Ge', 'I')
    s = ['data_gei2', '_cell_length_a 4.13', '_cell_length_b 4.13',
         '_cell_length_c 6.79', '_cell_angle_alpha 90', '_cell_angle_beta 90',
         '_cell_angle_gamma 120']
    if formula:
        s.append("_chemical_formula_sum 'Ge I2'")
    s.append("_symmetry_space_group_name_H-M 'P -3 m 1'")
    if stated:
        s += ['loop_', '_atom_type_symbol', '_atom_type_oxidation_number',
              'Ge2+ 2', 'I1- -1']
    s += ['loop_', '_atom_site_label', '_atom_site_type_symbol',
          '_atom_site_fract_x', '_atom_site_fract_y', '_atom_site_fract_z',
          '_atom_site_occupancy', f'Ge1 {t} 0 0 0 1', f'I1 {x} 0.33333 0.66667 0.25 1']
    return '\n'.join(s) + '\n'


def run(tmp_path, text, name='x.cif', ox=None):
    p = tmp_path / name
    p.write_text(text)
    return eir.check(p, oxidation_states=ox)


@pytest.mark.parametrize('mode', ['stated', 'absent', 'zero'])
def test_a_pair_with_no_parameters_is_r1_however_written(tmp_path, mode):
    # Ra-O has no parameters at any valence. Written without charges, or as
    # Ra0+ O0+, it was EXPUNGE (P, 'No M-X bonds found') until 2.0.51.
    r = run(tmp_path, rocksalt('RaO', mode))
    assert (r.tier, r.code) == ('NOT_ASSESSED', 'R1'), (r.tier, r.code, r.evidence)


@pytest.mark.parametrize('mode', ['absent', 'zero'])
def test_mno_with_no_valence_is_flag_and_names_it(tmp_path, mode):
    r = run(tmp_path, rocksalt('MnO', mode))
    assert (r.tier, r.code, r.reason) == ('FLAG', 'M15', 'valence_assumed')
    assert r.evidence.startswith('Mn taken as +2'), r.evidence
    assert set(r.sites['bvs_valence_source']) == {'database'}


def test_mno_stated_or_given_is_judged_in_full(tmp_path):
    assert run(tmp_path, rocksalt('MnO', 'stated')).tier == 'ACCEPT'
    r = run(tmp_path, rocksalt('MnO', 'absent'), name='y.cif',
            ox={'Mn': 2, 'O': -2})
    assert r.tier == 'ACCEPT'


def test_gei2_with_no_valence_is_flag_and_says_the_formula_does_not_balance(tmp_path):
    # Ge's one usual valence is +4, which GeI2 does not balance
    r = run(tmp_path, gei2())
    assert (r.tier, r.code) == ('FLAG', 'M15')
    assert r.evidence.startswith('Ge taken as +4') and 'sums to' not in r.evidence
    r = run(tmp_path, gei2(formula=True), name='y.cif')
    assert (r.tier, r.code) == ('FLAG', 'M15')
    assert 'the formula Ge I2 sums to +2' in r.evidence, r.evidence
    # stated, it is judged on its estimate as before
    r = run(tmp_path, gei2(stated=True), name='z.cif')
    assert (r.tier, r.code) == ('FLAG', 'M13')


def test_a_balanced_formula_is_not_remarked_on(tmp_path):
    r = run(tmp_path, rocksalt('MnO', 'absent', formula=True))
    assert r.code == 'M15' and 'sums to' not in r.evidence


def poly(x_el, d, formula=False, a=7.0):
    # a cubic Ba-XO4 test cell, XO4 tetrahedron at the origin, X-O = d
    x = round(d / (a * 3 ** 0.5), 5)
    s = ['data_poly'] + [f'_cell_length_{c} {a}' for c in 'abc'] + [
        f'_cell_angle_{c} 90' for c in ('alpha', 'beta', 'gamma')]
    if formula:
        s.append(f"_chemical_formula_sum 'Ba {x_el} O4'")
    s += ["_symmetry_space_group_name_H-M 'P -4 3 m'", 'loop_', '_atom_site_label',
          '_atom_site_type_symbol', '_atom_site_fract_x', '_atom_site_fract_y',
          '_atom_site_fract_z', '_atom_site_occupancy', 'Ba1 Ba 0.5 0.5 0.5 1',
          f'{x_el}1 {x_el} 0 0 0 1', f'O1 O {x} {x} {x} 1']
    return '\n'.join(s) + '\n'


def test_a_polyanion_centre_is_assumed_positive(tmp_path):
    # Lowest first, S was taken as S(2-) at the centre of a sulfate and the
    # site came out R1, 'S(-2) to O'. It takes the first positive valence.
    r = run(tmp_path, poly('S', 1.47, formula=True))
    s = r.sites.set_index('element')
    assert float(s.loc['S', 'bvs_valence']) == 6, s.loc['S', 'bvs_valence']
    assert r.tier == 'FLAG' and set(r.sites['pgrm_code']) == {'M15'}, (r.code, r.evidence)
    assert 'R1' not in set(r.sites['pgrm_code'])


def test_an_element_with_no_usual_valence_says_so(tmp_path):
    # Np has no usual valence listed: R1 says there was none to assume,
    # rather than summing Np(0); stated, it is assessed
    s = rocksalt('MnO', 'absent').replace('Mn', 'Np').replace('4.445', '4.90')
    r = run(tmp_path, s)
    assert (r.code, r.reason) == ('R1', 'no_valence_to_assume'), (r.code, r.reason, r.evidence)
    assert r.evidence.startswith('Np: the file states no usable valence')
    r = run(tmp_path, s, name='y.cif', ox={'Np': 2, 'O': -2})
    assert r.reason != 'no_valence_to_assume' and r.code != 'M15'


def test_a_pair_with_no_parameters_at_its_usual_valence_is_r1(tmp_path):
    # Pm's usual valence is +3, and no Pm-O parameters exist at any valence:
    # without charges the pair was dropped and the file EXPUNGE (P)
    for mode, name in (('absent', 'x.cif'), ('zero', 'y.cif'), ('stated', 'z.cif')):
        s = rocksalt('MnO', mode).replace('Mn2+', 'Pm3+').replace('Mn0+', 'Pm0+').replace(
            'Mn', 'Pm').replace(' 2\n', ' 3\n', 1).replace('4.445', '5.1')
        r = run(tmp_path, s, name=name)
        assert (r.code, r.reason) == ('R1', 'no_bond_valence_parameters'), (mode, r.code, r.evidence)


def test_what_counts_as_stated(tmp_path):
    # charges on the cation's atoms, a fractional valence, or the user's
    # valence for the cation: not assumed, so not M15; an unstated anion
    # charge (O as -2) is not flagged
    def ions(t_mn, t_o, loop=None):
        s = ['data_mno'] + [f'_cell_length_{c} 4.445' for c in 'abc'] + [
            f'_cell_angle_{c} 90' for c in ('alpha', 'beta', 'gamma')] + [
            "_symmetry_space_group_name_H-M 'F m -3 m'"]
        if loop:
            s += ['loop_', '_atom_type_symbol', '_atom_type_oxidation_number'] + loop
        s += ['loop_', '_atom_site_label', '_atom_site_type_symbol', '_atom_site_fract_x',
              '_atom_site_fract_y', '_atom_site_fract_z', '_atom_site_occupancy',
              f'Mn1 {t_mn} 0 0 0 1', f'O1 {t_o} 0.5 0.5 0.5 1']
        return '\n'.join(s) + '\n'
    assert run(tmp_path, ions('Mn2+', 'O')).code != 'M15'
    assert run(tmp_path, ions('Mn2.5+', 'O2-', ['Mn2.5+ 2.5', 'O2- -2']), name='f.cif').code != 'M15'
    assert run(tmp_path, ions('Mn', 'O'), name='u.cif', ox={'Mn': 2}).code != 'M15'
    # the user gave only the anion: the cation is still assumed
    assert run(tmp_path, ions('Mn', 'O'), name='a.cif', ox={'O': -2}).code == 'M15'


def test_a_noble_gas_guest_stays_out(tmp_path):
    # Xe0+ in a TiO3 framework was left out before 2.0.51 and still is
    s = ['data_guest'] + [f'_cell_length_{c} 3.95' for c in 'abc'] + [
        f'_cell_angle_{c} 90' for c in ('alpha', 'beta', 'gamma')] + [
        "_symmetry_space_group_name_H-M 'P m -3 m'", 'loop_', '_atom_type_symbol',
        '_atom_type_oxidation_number', 'Ti4+ 4', 'O2- -2', 'Xe0+ 0', 'loop_',
        '_atom_site_label', '_atom_site_type_symbol', '_atom_site_fract_x',
        '_atom_site_fract_y', '_atom_site_fract_z', '_atom_site_occupancy',
        'Ti1 Ti4+ 0 0 0 1', 'O1 O2- 0.5 0 0 1', 'Xe1 Xe0+ 0.5 0.5 0.5 1']
    r = run(tmp_path, '\n'.join(s) + '\n')
    assert 'Xe' not in set(r.sites['element']) and r.code != 'R1', (r.code, r.evidence)


# ---- #100: an assumed valence does not condemn -----------------------------
def test_a_contact_judged_at_an_assumed_valence_is_flagged_not_expunged(tmp_path):
    # Mn(2+)-O has a measured minimum and Mn-O at 1.72 A is under 0.9 of it,
    # but Mn(5+) and Mn(7+) bond closer still: which one it is, only the file says.
    # Stated, it is flagged for the bond itself (M8; EXPUNGE until #116).
    r = run(tmp_path, rocksalt('MnO small', 'stated'))
    assert (r.tier, r.code, r.reason) == (
        'FLAG', 'M8', 'contact_short_of_measured'), (r.code, r.evidence)
    r = run(tmp_path, rocksalt('MnO small', 'absent'))
    assert (r.tier, r.code) == ('FLAG', 'M15'), (r.code, r.evidence)
    assert 'does not fit its surroundings' in r.evidence
    assert 'a ratio of' in r.evidence


@pytest.mark.parametrize('mode', ['stated', 'absent', 'zero'])
def test_an_ion_with_one_valence_is_condemned_however_written(tmp_path, mode):
    r = run(tmp_path, rocksalt('MgO small', mode))
    assert (r.tier, r.code) == ('EXPUNGE', 'G6'), (r.code, r.evidence)


def identity_only_srtio3(charges):
    # Pm-3m SrTiO3 with only the identity operation: Ti has two oxygens left
    sr, ti, o = ('Sr2+', 'Ti4+', 'O2-') if charges else ('Sr', 'Ti', 'O')
    s = ['data_sto', '_cell_length_a 3.905', '_cell_length_b 3.905',
         '_cell_length_c 3.905', '_cell_angle_alpha 90', '_cell_angle_beta 90',
         '_cell_angle_gamma 90', "_symmetry_space_group_name_H-M 'P 1'"]
    if charges:
        s += ['loop_', '_atom_type_symbol', '_atom_type_oxidation_number',
              'Sr2+ 2', 'Ti4+ 4', 'O2- -2']
    s += ['loop_', '_atom_site_label', '_atom_site_type_symbol',
          '_atom_site_fract_x', '_atom_site_fract_y', '_atom_site_fract_z',
          '_atom_site_occupancy', f'Sr1 {sr} 0.5 0.5 0.5 1',
          f'Ti1 {ti} 0 0 0 1', f'O1 {o} 0.5 0 0 1']
    return '\n'.join(s) + '\n'


def test_missing_bonds_at_an_assumed_valence_are_flagged_and_said(tmp_path):
    r = run(tmp_path, identity_only_srtio3(True))
    assert (r.tier, r.code) == ('FLAG', 'M17'), (r.code, r.evidence)
    r = run(tmp_path, identity_only_srtio3(False))
    assert (r.tier, r.code) == ('FLAG', 'M15'), (r.code, r.evidence)
    ti = r.sites.set_index('element').loc['Ti']
    assert ti['pgrm_code'] == 'M15' and 'at CN 2, below the smallest' in ti['pgrm_evidence']


# ---- #104: a covalent bond between ions of like sign is not a clash --------
def s2o6(charge=None, d=2.10):
    # one S2O6 unit, S-S = d, S-O 1.45 A, staggered, in a 10 A cube
    import math
    a, h, ax, rad = 10.0, 0.5, 0.35, 1.407
    ts, to = (f'S{charge}+', 'O2-') if charge else ('S', 'O')
    sites = [f'S{i + 1} {ts} 0.5 0.5 {round(h + sg * d / 2 / a, 5)} 1'
             for i, sg in enumerate((-1, 1))]
    n = 0
    for sg, turn in ((-1, 0), (1, 60)):
        for t in (0, 120, 240):
            n += 1
            x, y = (h + rad * f(math.radians(t + turn)) / a for f in (math.cos, math.sin))
            sites.append(f'O{n} {to} {x:.5f} {y:.5f} {h + sg * (d / 2 + ax) / a:.5f} 1')
    s = ['data_s2o6'] + [f'_cell_length_{x} {a}' for x in 'abc'] + [
        f'_cell_angle_{x} 90' for x in ('alpha', 'beta', 'gamma')]
    s.append("_symmetry_space_group_name_H-M 'P 1'")
    if charge:
        s += ['loop_', '_atom_type_symbol', '_atom_type_oxidation_number',
              f'S{charge}+ {charge}', 'O2- -2']
    s += ['loop_', '_atom_site_label', '_atom_site_type_symbol',
          '_atom_site_fract_x', '_atom_site_fract_y', '_atom_site_fract_z',
          '_atom_site_occupancy'] + sites
    return '\n'.join(s) + '\n'


@pytest.mark.parametrize('charge, d, tier, code', [
    (None, 2.10, 'NOT_ASSESSED', 'R8'),     # nobody says these S repel
    (5, 2.10, 'NOT_ASSESSED', 'R8'),        # dithionate: S(5+) has an electron
    (6, 2.10, 'FLAG', 'M16'),               # S(6+) has none: the charge or the atom
    (5, 1.40, 'EXPUNGE', 'G5')])            # too short for any S-S bond
def test_two_atoms_of_one_element_bonded_to_each_other(tmp_path, charge, d, tier, code):
    r = run(tmp_path, s2o6(charge, d))
    assert (r.tier, r.code) == (tier, code), (r.code, r.evidence)
    if code == 'R8':
        assert r.reason == 'covalent_contact' and 'S1-S2 2.100 A' in r.evidence


@pytest.mark.parametrize('el, q, d, want', [
    ('S', -2, 2.10, False), ('S', None, 2.10, True), ('S', -1, 2.10, True),
    ('Te', -2, 2.75, False), ('N', -3, 1.45, False), ('P', -3, 2.20, False),
    ('P', -2, 2.20, True)])
def test_two_anions_with_full_octets_do_not_bond(el, q, d, want):
    # charges the file states: S(2-) beside S(2-) is a clash
    assert eir.engine.covalent_contact(el, q, el, q, d) is want


def test_a_halogen_with_no_charge_beside_oxygen_is_not_a_clash(tmp_path):
    # Without a charge Eir takes Cl as chloride, and read ClO4 as chloride
    # and oxide 1.43 A apart. Given Cl=7 the group is assessed.
    r = run(tmp_path, poly('Cl', 1.43, formula=True))
    assert (r.tier, r.code) == ('NOT_ASSESSED', 'R8'), (r.code, r.evidence)
    assert 'Cl1-O1 1.430 A' in r.evidence
    r = run(tmp_path, poly('Cl', 1.43, formula=True), ox={'Ba': 1, 'Cl': 7, 'O': -2})
    assert r.code not in ('R8', 'G2'), (r.code, r.evidence)
    assert 'Cl' in set(r.sites['element'])
    # 1.83 A is longer than any such bond, so it stays a clash
    r = run(tmp_path, poly('Cl', 1.83, formula=True))
    assert (r.tier, r.code) == ('EXPUNGE', 'G2'), (r.code, r.evidence)
