"""Where a structure's valences come from (#67).

A pair with no bond valence parameters is NOT_ASSESSED (R1) however the file
is written, and a valence nobody stated can flag but never certify (M15).
"""
import pytest

import eir

ROCKSALT = {'RaO': ('Ra', 2, 5.40), 'MnO': ('Mn', 2, 4.445)}


def rocksalt(name, mode, formula=False):
    m, q, a = ROCKSALT[name]
    if mode == 'stated':
        tm, tx, loop = f'{m}{q}+', 'O2-', [f'{m}{q}+ {q}', 'O2- -2']
    elif mode == 'zero':
        tm, tx, loop = f'{m}0+', 'O0+', [f'{m}0+ 0', 'O0+ 0']
    else:
        tm, tx, loop = m, 'O', []
    s = [f'data_{name}'] + [f'_cell_length_{x} {a}' for x in 'abc'] + [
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
