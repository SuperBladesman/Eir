"""The reading stage, end to end: files written the way other programs write
them, through eir.check as a user would run it.

Each case is a FEATURE of a file, not the program that wrote it, and each is
a small synthetic structure; nothing here comes from the ICSD. Every case
but the last few was read wrongly, or not at all, by 2.0.46 before the
reading stage. VALIDATE_PARSING() in the notebook holds the same cases at
the level of the engine.
"""
import json
import re

import pandas as pd
import pytest

import eir

RUT = (4.7374, 4.7374, 3.1864, 90, 90, 90)
BONDS = ('loop_\n_geom_bond_atom_site_label_1\n_geom_bond_atom_site_label_2\n'
         '_geom_bond_distance\n_geom_bond_site_symmetry_2\n')


def cif(name, cell, sg, sites, loop=None, extra=''):
    a, b, c, al, be, ga = cell
    s = [f'data_{name}', f'_cell_length_a {a}', f'_cell_length_b {b}',
         f'_cell_length_c {c}', f'_cell_angle_alpha {al}', f'_cell_angle_beta {be}',
         f'_cell_angle_gamma {ga}', f"_symmetry_space_group_name_H-M '{sg}'"]
    if extra:
        s.append(extra)
    if loop:
        s += ['loop_', '_atom_type_symbol', '_atom_type_oxidation_number']
        s += [f'{t} {v}' for t, v in loop]
    s += ['loop_', '_atom_site_label', '_atom_site_type_symbol', '_atom_site_fract_x',
          '_atom_site_fract_y', '_atom_site_fract_z', '_atom_site_occupancy']
    s += [' '.join(map(str, row)) for row in sites]
    return '\n'.join(s) + '\n'


def sno2(**k):
    labels = k.pop('labels', ('Sn1', 'O1'))
    return cif('sno2', RUT, 'P 42/m n m',
               [(labels[0], 'Sn4+', 0, 0, 0, 1), (labels[1], 'O2-', 0.3056, 0.3056, 0, 1)],
               [('Sn4+', 4), ('O2-', -2)], **k)


def run(tmp_path, text, ox=None, name='x.cif'):
    p = tmp_path / name
    p.write_text(text)
    return eir.check(p, oxidation_states=ox)


def tin(r):
    s = r.sites[r.sites['element'] == 'Sn']
    assert len(s) == 1, list(r.sites['element'])
    return float(s.iloc[0]['bvs'])


def notes(r):
    v = r.structure.get('cif_reading_notes')
    return '' if v is None or v != v else str(v)


@pytest.fixture(scope='module')
def tin_reference(tmp_path_factory):
    return tin(run(tmp_path_factory.mktemp('ref'), sno2()))


def test_a_file_in_order_is_read_as_it_is(tmp_path):
    r = run(tmp_path, sno2(extra='_database_code_ICSD 12345'))
    assert (r.tier, r.code) == ('ACCEPT', '-')
    assert notes(r) == ''
    assert r.structure['cif_database'] == 'ICSD 12345'
    assert r.structure['cif_read_from'] == 'x.cif'


def test_placeholder_bond_list_is_set_aside(tmp_path, tin_reference):
    r = run(tmp_path, sno2() + BONDS + '? ? ? ?\n')
    assert (r.tier, r.code) == ('ACCEPT', '-')
    assert tin(r) == pytest.approx(tin_reference, abs=1e-3)
    assert 'placeholders' in notes(r)


def test_partial_author_bond_list_is_set_aside(tmp_path):
    srt = cif('srtio3', (3.905,) * 3 + (90,) * 3, 'P m -3 m',
              [('Sr1', 'Sr2+', 0.5, 0.5, 0.5, 1), ('Ti1', 'Ti4+', 0, 0, 0, 1),
               ('O1', 'O2-', 0.5, 0, 0, 1)],
              [('Sr2+', 2), ('Ti4+', 4), ('O2-', -2)])
    r = run(tmp_path, srt + BONDS + 'Ti1 O1 1.9525 .\n')
    assert set(r.sites['element']) == {'Sr', 'Ti'}
    assert 'set aside' in notes(r)


def test_empty_global_block_is_skipped(tmp_path):
    r = run(tmp_path, "data_global\n_journal_name_full 'Test'\n\n" + sno2())
    assert not isinstance(r, list)
    assert r.structure['cif_block'] == 'sno2'
    assert "'global' holds no atom sites" in notes(r)


def test_two_structures_in_one_file_are_both_checked(tmp_path, tin_reference):
    rs = run(tmp_path, sno2() + '\n' + sno2(), name='two.cif')
    assert isinstance(rs, list) and len(rs) == 2
    assert sorted(r.structure['filename'] for r in rs) == [
        'two__sno2.cif', 'two__sno2_2.cif']
    assert all(tin(r) == pytest.approx(tin_reference, abs=1e-3) for r in rs)


def test_one_structure_readable_one_not_both_reported(tmp_path):
    bad = '\n'.join(l for l in sno2().split('\n') if not l.startswith('_cell_'))
    rs = run(tmp_path, sno2() + '\n' + bad.replace('data_sno2', 'data_nocell'))
    assert isinstance(rs, list) and len(rs) == 2
    assert sorted(r.readable for r in rs) == [False, True]
    assert 'no cell' in [r for r in rs if not r.readable][0].evidence


def test_dummy_labels_are_made_unique(tmp_path, tin_reference):
    r = run(tmp_path, sno2(labels=('XX', 'XX')))
    assert tin(r) == pytest.approx(tin_reference, abs=1e-3)
    assert 'renamed XX_1 to XX_2' in notes(r)
    assert 'renamed XX_1 to XX_2' in r.report_html()      # said where it is read


def test_shared_position_under_another_elements_label(tmp_path):
    # Ni under the label 'Mg1': the index took magnesium's sum for it, and
    # post-processing stopped on the disagreement.
    r = run(tmp_path, cif('mgnio', (4.20,) * 3 + (90,) * 3, 'F m -3 m',
                          [('Mg1', 'Mg2+', 0, 0, 0, 0.5), ('Mg1', 'Ni2+', 0, 0, 0, 0.5),
                           ('O1', 'O2-', 0.5, 0.5, 0.5, 1)],
                          [('Mg2+', 2), ('Ni2+', 2), ('O2-', -2)]))
    assert set(r.sites['element']) == {'Mg', 'Ni'}
    assert r.tier == 'ACCEPT_HOMOVALENT'


def test_unquoted_space_group(tmp_path, tin_reference):
    r = run(tmp_path, sno2().replace("'P 42/m n m'", 'P 42/m n m'))
    assert tin(r) == pytest.approx(tin_reference, abs=1e-3)


def test_operations_in_an_untabulated_origin(tmp_path, tin_reference):
    import gemmi
    sh, inv = gemmi.Op('x+1/4,y+1/4,z'), gemmi.Op('x-1/4,y-1/4,z')
    ops = [(inv * o * sh).wrap().triplet()
           for o in gemmi.find_spacegroup_by_name('P 42/m n m').operations()]
    t = (['data_shifted'] + [f'_cell_{k} {v}' for k, v in zip(
        ('length_a', 'length_b', 'length_c', 'angle_alpha', 'angle_beta', 'angle_gamma'), RUT)]
         + ['loop_', '_symmetry_equiv_pos_as_xyz'] + [f"'{o}'" for o in ops]
         + ['loop_', '_atom_type_symbol', '_atom_type_oxidation_number', 'Sn4+ 4', 'O2- -2',
            'loop_', '_atom_site_label', '_atom_site_type_symbol', '_atom_site_fract_x',
            '_atom_site_fract_y', '_atom_site_fract_z', '_atom_site_occupancy',
            'Sn1 Sn4+ 0.75 0.75 0 1', 'O1 O2- 0.0556 0.0556 0 1'])
    r = run(tmp_path, '\n'.join(t) + '\n')
    assert (r.tier, r.code) == ('ACCEPT', '-')
    assert tin(r) == pytest.approx(tin_reference, abs=1e-3)
    assert 'moved the origin' in notes(r)


def test_carbonate_is_not_expunged_for_its_own_edge(tmp_path):
    r = run(tmp_path, cif('calcite', (4.9896, 4.9896, 17.061, 90, 90, 120), 'R -3 c',
                          [('Ca1', 'Ca2+', 0, 0, 0, 1), ('C1', 'C4+', 0, 0, 0.25, 1),
                           ('O1', 'O2-', 0.2578, 0, 0.25, 1)],
                          [('Ca2+', 2), ('C4+', 4), ('O2-', -2)]))
    assert r.code != 'G2' and r.tier != 'EXPUNGE'
    assert float(r.structure['polyanion_edge_min']) == pytest.approx(2.228, abs=0.02)


def test_hexafluorophosphate_is_not_expunged_for_its_own_edge(tmp_path):
    r = run(tmp_path, cif('napf6', (7.61,) * 3 + (90,) * 3, 'F m -3 m',
                          [('P1', 'P5+', 0, 0, 0, 1), ('Na1', 'Na1+', 0.5, 0.5, 0.5, 1),
                           ('F1', 'F1-', 0.2103, 0, 0, 1)],
                          [('P5+', 5), ('Na1+', 1), ('F1-', -1)]))
    assert r.code != 'G2'
    assert float(r.structure['polyanion_edge_min']) == pytest.approx(2.263, abs=0.02)


def test_molecular_carbon_is_not_assessed_and_says_why(tmp_path):
    t = cif('mapbi3', (6.33,) * 3 + (90,) * 3, 'P 1',
            [('Pb1', 'Pb2+', 0, 0, 0, 1), ('I1', 'I1-', 0.5, 0, 0, 1),
             ('I2', 'I1-', 0, 0.5, 0, 1), ('I3', 'I1-', 0, 0, 0.5, 1),
             ('C1', 'C', 0.383, 0.5, 0.5, 1), ('N1', 'N', 0.617, 0.5, 0.5, 1)])
    r = run(tmp_path, t, ox={'Pb': 2, 'I': -1, 'C': -4, 'N': -3})
    assert (r.tier, r.code, r.reason) == ('NOT_ASSESSED', 'R1', 'molecular_carbon')
    assert 'C1-N1' in r.evidence
    assert 'covalent' in r.verdict().lower()
    assert '<html' in r.report_html().lower()


def test_an_item_given_twice_differently_says_which(tmp_path):
    r = run(tmp_path, sno2().replace('_cell_length_c', '_cell_length_a 4.70\n_cell_length_c'))
    assert not r.readable
    assert "_cell_length_a twice, as '4.7374' and '4.70'" in r.evidence


def test_repeats_that_agree_are_read(tmp_path, tin_reference):
    r = run(tmp_path, sno2().replace(
        '_cell_length_c', '_cell_length_a 4.7374\n_cell_measurement_temperature 293\n'
        '_cell_measurement_temperature 295\n_cell_length_c'))
    assert tin(r) == pytest.approx(tin_reference, abs=1e-3)
    assert 'with the same value: kept one' in notes(r)
    assert 'kept the first (293)' in notes(r)


def kclo4(cl_type='Cl7+', cl_state=7):
    a = 5.0
    x = round(1.43 / (3 ** 0.5 * a), 5)
    return cif('kclo4', (a,) * 3 + (90,) * 3, 'P -4 3 m',
               [('Cl1', cl_type, 0, 0, 0, 1), ('K1', 'K1+', 0.5, 0.5, 0.5, 1),
                ('O1', 'O2-', x, x, x, 1)],
               [(cl_type, cl_state), ('K1+', 1), ('O2-', -2)])


def test_a_perchlorate_typed_cl7_is_not_expunged_for_its_own_bonds(tmp_path):
    # 42 of 49 ICSD Li, Na and K chlorine oxysalts were expunged on G2 for
    # their Cl-O bonds, read as two anions 1.43 A apart.
    r = run(tmp_path, kclo4())
    cl = r.sites[r.sites['element'] == 'Cl'].iloc[0]
    assert float(cl['bvs']) == pytest.approx(7.0, abs=0.1)
    assert r.code != 'G2'
    assert float(r.structure['polyanion_edge_min']) == pytest.approx(2.335, abs=0.02)
    assert str(r.structure['anion_worst_label']).startswith('O')


def test_the_cations_of_a_perchlorate_are_not_bonded_to_its_cl(tmp_path):
    # Li 3.46 A from Cl(7+), inside the bond search: Li-Cl was selected as a
    # bond, and with no measured Li-Cl lengths the site was NOT_ASSESSED (R3)
    a = 4.0
    x = round(1.43 / (3 ** 0.5 * a), 5)
    r = run(tmp_path, cif('liclo4', (a,) * 3 + (90,) * 3, 'P -4 3 m',
                          [('Cl1', 'Cl7+', 0, 0, 0, 1), ('Li1', 'Li1+', 0.5, 0.5, 0.5, 1),
                           ('O1', 'O2-', x, x, x, 1)],
                          [('Cl7+', 7), ('Li1+', 1), ('O2-', -2)]))
    li = r.sites[r.sites['element'] == 'Li'].iloc[0]
    assert li['ligand_types'] == 'O'


def test_alternative_positions_are_not_a_g1_contact(tmp_path):
    # an orientationally disordered nitrite, N 1/6 and O 1/3 on the cube
    # axes: two orientations put N and O 0.53 A apart, never together
    r = run(tmp_path, cif('nano2', (4.4,) * 3 + (90,) * 3, 'P m -3 m',
                          [('Na1', 'Na1+', 0, 0, 0, 1), ('N1', 'N3+', 0.5, 0.5, 0.58, 0.16667),
                           ('O1', 'O2-', 0.5, 0.5, 0.70, 0.33333)],
                          [('Na1+', 1), ('N3+', 3), ('O2-', -2)]))
    assert r.code != 'G1'
    assert 'N1-O1 0.528 A' in str(r.structure['alternative_contacts_set_aside'])


def _split_oxygen(tmp_path, occ):
    # two oxygen positions 2.0 A apart (under the 2.35 A floor), each at occ
    return run(tmp_path, cif('split_o', (5.0,) * 3 + (90,) * 3, 'P 1',
                             [('Na1', 'Na1+', 0, 0, 0, 1),
                              ('O1', 'O2-', 0.5, 0.5, 0.3, occ),
                              ('O2', 'O2-', 0.5, 0.5, 0.7, occ)],
                             [('Na1+', 1), ('O2-', -2)]))


def test_close_anion_pairs_are_reported_as_complementary(tmp_path):
    # #94: occupancies summing to 1.00 are alternatives; say so
    r = _split_oxygen(tmp_path, 0.5)
    assert r.code != 'G2'
    assert '1 anion pair(s) under the floor: 1 complementary' in str(
        r.structure['anion_close_pairs'])
    assert ', 0 not' in str(r.structure['anion_close_pairs'])


def test_g2_on_an_overfull_pair_reports_the_forced_co_occupation(tmp_path):
    # #94: 0.69 + 0.69 cannot be filled one at a time; at least 0.38 of
    # cells must hold both, and the evidence says so. Reporting only: the
    # verdict is G2 with or without the extra text.
    r = _split_oxygen(tmp_path, 0.69)
    assert r.code == 'G2'
    acp = str(r.structure['anion_close_pairs'])
    assert '1 not' in acp
    assert 'O1-O2 2.000 A' in acp
    assert 'sum to 1.38' in acp and 'at least 0.38' in acp
    # #116: 0.59 + 0.59, together in 18% of cells, is flagged, not condemned
    r = _split_oxygen(tmp_path, 0.59)
    assert (r.tier, r.code) == ('FLAG', 'M11'), (r.code, r.evidence)


@pytest.mark.parametrize('angle, edge, tier', [
    (90, 1.810, 'EXPUNGE'), (70, 1.468, 'FLAG')])    # 1.468 A: a peroxide's bond
def test_a_crushed_carbonate_is_still_caught(tmp_path, angle, edge, tier):
    import math
    a, c0 = 8.0, 0.5
    o = [(c0 + 1.28 * math.cos(math.radians(t)) / a,
          c0 + 1.28 * math.sin(math.radians(t)) / a) for t in (0, angle, 190)]
    sites = [('Ca1', 'Ca2+', 0.5, 0.5, 0.8, 1), ('C1', 'C4+', 0.5, 0.5, 0.5, 1)]
    sites += [(f'O{k + 1}', 'O2-', round(x, 5), round(y, 5), 0.5, 1) for k, (x, y) in enumerate(o)]
    r = run(tmp_path, cif('crushed', (a,) * 3 + (90,) * 3, 'P 1', sites,
                          [('Ca2+', 2), ('C4+', 4), ('O2-', -2)]))
    if tier == 'EXPUNGE':
        assert float(r.structure['anion_anion_min']) == pytest.approx(edge, abs=0.01)
    else:
        assert f'{edge:.3f} A' in str(r.structure['near_contact'])
    assert r.tier == tier, (r.code, r.evidence)


def li2o(a):
    return cif('li2o', (a,) * 3 + (90,) * 3, 'F m -3 m',
               [('Li1', 'Li1+', 0.25, 0.25, 0.25, 1), ('O1', 'O2-', 0, 0, 0, 1)],
               [('Li1+', 1), ('O2-', -2)])


def test_li2o_is_not_expunged_for_its_li_li_contact(tmp_path):
    # 15 of 20 ICSD Li2O entries were expunged on G5 at Li-Li 2.31 A
    r = run(tmp_path, li2o(4.61))
    assert r.code != 'G5'
    assert 'Li1-Li1 2.305 A, floor 2.00 A' == r.structure['cation_cation_contact']


def test_li3n_is_not_expunged_for_its_li_li_contact(tmp_path):
    # and 30 of 34 Li3N at 2.10 A, the Li-Li distance of the Li2N layer
    r = run(tmp_path, cif('li3n', (3.648, 3.648, 3.875, 90, 90, 120), 'P 6/m m m',
                          [('N1', 'N3-', 0, 0, 0, 1), ('Li1', 'Li1+', 0, 0, 0.5, 1),
                           ('Li2', 'Li1+', 0.33333, 0.66667, 0, 1)],
                          [('N3-', -3), ('Li1+', 1)]))
    assert r.code != 'G5'
    assert str(r.structure['cation_cation_contact']).startswith('Li2-Li2 2.106 A')


def test_lithium_closer_than_its_floor_is_still_caught(tmp_path):
    # the Li-O bonds are as impossible, and G6 is asked first (#116)
    r = run(tmp_path, li2o(3.60))
    assert r.tier == 'EXPUNGE' and r.code in ('G5', 'G6')
    assert 'Li1-Li1 1.800 A, floor 2.00 A' in str(r.structure['cation_cation_contact'])


def test_a_half_filled_nitrite_sums_its_oxygens_in_full(tmp_path):
    # where the N of a disordered nitrite is, its two O are: ICSD 152184
    # summed N(3+) to 1.44 at O weights of 0.5 and was expunged on G7
    r = run(tmp_path, cif('half_nitrite', (6.0,) * 3 + (90,) * 3, 'P 1',
                          [('Na1', 'Na1+', 0, 0, 0, 1), ('N1', 'N3+', 0.5, 0.5, 0.5, 0.5),
                           ('O1', 'O2-', 0.6743, 0.5, 0.61105, 0.5),
                           ('O2', 'O2-', 0.3257, 0.5, 0.61105, 0.5)],
                          [('Na1+', 1), ('N3+', 3), ('O2-', -2)]))
    n = r.sites[r.sites['element'] == 'N'].iloc[0]
    assert float(n['bvs']) == pytest.approx(2.77, abs=0.05)
    assert n['ligand_occupancy_conditional'] == 'O1, O2'


def test_a_perchlorate_spread_over_four_orientations_keeps_plain_weights(tmp_path):
    # 16 O at 0.25 around a Cl at 0.25: given Cl, that is more O than ClO4
    # holds, so the plain weights stand (ICSD 117375 summed Cl(7+) to 53)
    import math
    a, d = 8.0, 1.43
    dirs = [(sx, sy, sz) for sx in (1, -1) for sy in (1, -1) for sz in (1, -1)]
    dirs += [(sx * math.sqrt(2), 0, sz) for sx in (1, -1) for sz in (1, -1)]
    dirs += [(0, sy * math.sqrt(2), sz) for sy in (1, -1) for sz in (1, -1)]
    f = d / (a * math.sqrt(3))
    sites = [('K1', 'K1+', 0, 0, 0, 1), ('Cl1', 'Cl7+', 0.5, 0.5, 0.5, 0.25)]
    sites += [(f'O{k + 1}', 'O2-', round(0.5 + x * f, 5), round(0.5 + y * f, 5),
               round(0.5 + z * f, 5), 0.25) for k, (x, y, z) in enumerate(dirs)]
    r = run(tmp_path, cif('spread_clo4', (a,) * 3 + (90,) * 3, 'P 1', sites,
                          [('K1+', 1), ('Cl7+', 7), ('O2-', -2)]))
    cl = r.sites[r.sites['element'] == 'Cl'].iloc[0]
    assert float(cl['bvs']) == pytest.approx(7.0, abs=0.2)
    assert pd.isna(cl['ligand_occupancy_conditional'])


def p2(na1, na2, extra=(), types=()):
    # P2-type NaCoO2: Na on 2b and 2d, a/sqrt(3) = 1.634 A apart
    return cif('p2', (2.83, 2.83, 10.9, 90, 90, 120), 'P 63/m m c',
               [('Co1', 'Co3+', 0, 0, 0, 1), ('O1', 'O2-', 0.33333, 0.66667, 0.0925, 1),
                ('Na1', 'Na1+', 0, 0, 0.25, na1), ('Na2', 'Na1+', 0.66667, 0.33333, 0.25, na2)]
               + list(extra),
               [('Na1+', 1), ('Co3+', 3), ('O2-', -2), ('Ca2+', 2)] + list(types))


def test_mobile_ions_on_partly_filled_positions_are_flagged(tmp_path):
    # over-full by 0.20, as an ionic conductor's mobile ion often is
    r = run(tmp_path, p2(0.60, 0.60))
    assert (r.tier, r.code) == ('FLAG', 'M11')
    assert 'positions 0.600 and 0.600 filled' in r.evidence


def test_beside_a_full_position_the_pair_is_still_expunged(tmp_path):
    r = run(tmp_path, p2(1.0, 0.60))
    assert (r.tier, r.code) == ('EXPUNGE', 'G5')


def test_a_shared_position_counts_everything_on_it(tmp_path):
    # 2d shared by Na 0.45 and Ca 0.45: label by label 0.90, position by
    # position 1.35 (ICSD 164286, Li and Fe on 8a and 16c, sums to 1.70)
    r = run(tmp_path, p2(0.45, 0.45, [('Ca2', 'Ca2+', 0.66667, 0.33333, 0.25, 0.45)]))
    assert (r.tier, r.code) == ('EXPUNGE', 'G5')
    assert 'Na1-Ca2 1.634 A, floor 2.20 A' in r.evidence


def test_a_template_with_no_atoms_says_so(tmp_path):
    r = run(tmp_path, "# GSAS-II phase information template file\ndata_template\n"
                      "_pd_phase_name ?\n")
    assert not r.readable
    assert 'no data block holds atom sites' in r.evidence


def test_the_copy_as_read_is_kept_and_found(tmp_path):
    (tmp_path / 'a.cif').write_text(sno2(labels=('XX', 'XX')))
    (tmp_path / 'b.cif').write_text(sno2())
    res = eir.check_folder(tmp_path, verbose=False)
    d = tmp_path / 'outputs' / 'as_read'
    assert (d / 'a.cif').exists() and not (d / 'b.cif').exists()
    assert json.loads((d / 'manifest.json').read_text()) == ['a.cif']
    e = eir.engine
    assert e.cif_path_for(tmp_path, 'a.cif') == str(d / 'a.cif')
    assert e.cif_path_for(tmp_path, 'b.cif') == str(tmp_path / 'b.cif')
    assert len(res) == 2


# ---- 2.0.49: labels written at one position (#49) ---------------------------
MGO = (4.2112, 4.2112, 4.2112, 90, 90, 90)
MG = ('Mg1', 'Mg2+', 0, 0, 0, 1)
OX = ('O1', 'O2-', 0.5, 0.5, 0.5, 1)


def mgo(sites):
    return cif('mgo', MGO, 'F m -3 m', sites,
               [('Mg2+', 2), ('Ca2+', 2), ('O2-', -2), ('F1-', -1)])


@pytest.mark.parametrize('extra, code', [
    (('O2', 'O2-', 0, 0.5, 0.5, 1), 'G1'),     # O on the cations' orbit
    (('Mg2', 'Mg2+', 0, 0, 0, 1), 'G5'),       # one label written twice
    (('F1', 'F1-', 0.5, 0.5, 0.5, 1), 'G2'),   # O and F both full
    (('Ca1', 'Ca2+', 0, 0, 0, 1), 'G5'),       # Mg and Ca both full
    (('O2', 'O2-', 0.5, 0.5, 0.5, 1), 'G2'),   # O written twice
    (('O2', 'O2-', 0.0012, 0, 0, 1), 'G1')])   # O 0.005 A from Mg
def test_labels_that_overfill_one_position_are_expunged(tmp_path, extra, code):
    r = run(tmp_path, mgo([MG, OX, extra]))
    assert (r.tier, r.code) == ('EXPUNGE', code), r.evidence
    assert r.reason == 'position_overfilled', r.reason
    assert 'total occupancy 2.000 against at most 1.020' in r.evidence
    assert r.structure.get('position_occupancy_plausible') is False


def test_h_and_d_written_at_one_position_count_as_any_other_overfill(tmp_path):
    # decided for 2.0.49: H and D are summed like any other label, although
    # since 2.0.15 H decides no other gate
    txt = cif('mgo', MGO, 'F m -3 m',
              [MG, OX, ('H1', 'H1+', 0.25, 0.25, 0.25, 0.7),
               ('D1', 'D1+', 0.25, 0.25, 0.25, 0.7)],
              [('Mg2+', 2), ('O2-', -2), ('H1+', 1), ('D1+', 1)])
    r = run(tmp_path, txt)
    assert (r.tier, r.code) == ('EXPUNGE', 'G5'), r.evidence
    assert 'H1 and D1 written at one position, total occupancy 1.400' in r.evidence


NO_SITES = 'No cation site could be assessed'


def test_an_anion_only_on_the_cation_orbit_is_still_expunged(tmp_path):
    # O written on Mg's 4a orbit with 4b empty: no bond survives, and the
    # file is condemned as P before any position is summed, with the reason
    # (#55)
    r = run(tmp_path, mgo([MG, ('O1', 'O2-', 0, 0.5, 0.5, 1)]))
    assert (r.tier, r.code) == ('EXPUNGE', 'P'), r.evidence
    assert NO_SITES in str(r.failure), r.failure


def test_a_file_with_no_assessable_site_is_counted_as_failed(tmp_path):
    # #55: in a folder run it was in neither table and not counted as failed
    (tmp_path / 'ok.cif').write_text(mgo([MG, OX]))
    (tmp_path / 'empty.cif').write_text(mgo([MG, ('O1', 'O2-', 0, 0.5, 0.5, 1)]))
    res = eir.check_folder(tmp_path, verbose=False)
    assert list(res.structures['filename']) == ['ok.cif']
    assert NO_SITES in res.failed.get('empty.cif', ''), res.failed
    assert '1 unreadable' in repr(res)


def test_the_summary_counts_an_overfilled_position_as_a_screen(tmp_path):
    (tmp_path / 'ok.cif').write_text(mgo([MG, OX]))
    # O written twice, which passed every other screen on 2.0.48
    (tmp_path / 'bad.cif').write_text(mgo([MG, OX, ('O2', 'O2-', 0.5, 0.5, 0.5, 1)]))
    res = eir.check_folder(tmp_path, verbose=False)
    st = res.structures.set_index('filename')
    assert st.loc['bad.cif', 'position_occupancy_plausible'] in (False, 'False')
    assert st.loc['ok.cif', 'position_occupancy_plausible'] in (True, 'True')
    assert int(st.loc['bad.cif', 'n_screens_failed']) == 1
    assert int(st.loc['ok.cif', 'n_screens_failed']) == 0
    assert 'position occupancy' in res.summary
    assert re.search(r'Passed every test\s+1 of 2', res.summary), res.summary


def test_a_mixed_site_summing_to_one_is_not_overfilled(tmp_path):
    r = run(tmp_path, mgo([('Mg1', 'Mg2+', 0, 0, 0, 0.5),
                           ('Ca1', 'Ca2+', 0, 0, 0, 0.5), OX]))
    assert r.tier != 'EXPUNGE', (r.code, r.evidence)


def test_refined_occupancies_get_three_esds_and_fixed_ones_rounding(tmp_path):
    # the same 1.32: within 3 combined esd of 0.90(8) + 0.42(8), over the
    # 0.02 that rounding allows fixed values
    ok = run(tmp_path, mgo([('Mg1', 'Mg2+', 0, 0, 0, '0.90(8)'),
                            ('Ca1', 'Ca2+', 0, 0, 0, '0.42(8)'), OX]), name='a.cif')
    bad = run(tmp_path, mgo([('Mg1', 'Mg2+', 0, 0, 0, 0.90),
                             ('Ca1', 'Ca2+', 0, 0, 0, 0.42), OX]), name='b.cif')
    assert ok.tier != 'EXPUNGE', (ok.code, ok.evidence)
    assert (bad.tier, bad.code) == ('EXPUNGE', 'G5'), bad.evidence


@pytest.mark.parametrize('ca, tier', [(0.16, 'FLAG'), (0.39, 'FLAG'), (0.41, 'EXPUNGE')])
def test_a_position_is_condemned_from_thirty_per_cent_over(tmp_path, ca, tier):
    # #120: 1.06 and 1.29 atoms on one position are flagged, 1.31 is condemned
    r = run(tmp_path, mgo([('Mg1', 'Mg2+', 0, 0, 0, 0.90), ('Ca1', 'Ca2+', 0, 0, 0, ca), OX]))
    assert r.tier == tier, (r.code, r.evidence)
    assert r.code == ('G5' if tier == 'EXPUNGE' else 'M11'), (r.code, r.evidence)
    assert f'total occupancy {0.9 + ca:.3f}' in r.evidence


@pytest.mark.parametrize('occ, tier', [(1.01, None), (1.28, 'FLAG'), (2.0, 'EXPUNGE')])
def test_one_label_above_one_atom_is_not_accepted(tmp_path, occ, tier):
    # #118: a position with one label was never looked at, and MgO with two
    # oxygens on each site was ACCEPT
    r = run(tmp_path, mgo([MG, ('O1', 'O2-', 0.5, 0.5, 0.5, occ)]))
    if tier is None:
        assert r.tier.startswith('ACCEPT') or r.code not in ('M11', 'G2'), (r.code, r.evidence)
    else:
        assert r.tier == tier, (r.code, r.evidence)
        assert f'total occupancy {occ:.3f}' in r.evidence


# ---- #102: ordinary disorder is not a clash ---------------------------------
def test_a_position_over_filled_by_a_slip_is_flagged(tmp_path):
    # 1.03 with fixed values is over rounding, but not an atom out of place
    r = run(tmp_path, mgo([('Mg1', 'Mg2+', 0, 0, 0, 0.90),
                           ('Ca1', 'Ca2+', 0, 0, 0, 0.13), OX]))
    assert (r.tier, r.code, r.reason) == (
        'FLAG', 'M11', 'occupancies_slightly_over'), (r.code, r.evidence)
    assert 'total occupancy 1.030' in r.evidence


def close_oxygens(o7):
    # an MgO6 octahedron (2.10 A) with a seventh O 1.8 A beyond the first
    a, d, h = 9.0, 2.10 / 9.0, 0.5
    o = [(h + d, h, h), (h - d, h, h), (h, h + d, h), (h, h - d, h), (h, h, h + d), (h, h, h - d)]
    sites = [('Mg1', 'Mg2+', h, h, h, 1)]
    sites += [(f'O{i + 1}', 'O2-', round(x, 5), round(y, 5), round(z, 5), 1)
              for i, (x, y, z) in enumerate(o)]
    sites += [('O7', 'O2-', round(h + 3.9 / a, 5), h, h, o7)]
    return cif('slip', (a,) * 3 + (90,) * 3, 'P 1', sites, [('Mg2+', 2), ('O2-', -2)])


@pytest.mark.parametrize('o2, code', [(0.03, 'M11'), (0.10, 'M11'), (0.35, 'G2')])
def test_a_close_pair_over_filled_by_a_slip_is_flagged(tmp_path, o2, code):
    r = run(tmp_path, close_oxygens(o2))
    s = r.structure
    if code == 'G2':
        assert (r.tier, r.code) == ('EXPUNGE', 'G2'), (r.code, r.evidence)
        assert not str(s['occupancy_slip']).startswith('O1')
    else:
        assert (r.tier, r.code) == ('FLAG', 'M11'), (r.code, r.evidence)
        assert (f'1.800 A apart, occupancies sum to {1 + o2:.3f}'
                in str(s['occupancy_slip']))


def k_and_water(k, w):
    # K with six O at 2.95 A, and a seventh 1.50 A away on the diagonal
    a, d, q = 9.0, 2.95 / 9.0, 1.5 / 3 ** 0.5 / 9.0
    h = 0.5
    o = [(h + d, h, h), (h - d, h, h), (h, h + d, h), (h, h - d, h), (h, h, h + d), (h, h, h - d)]
    sites = [('K1', 'K1+', h, h, h, k)]
    sites += [(f'O{i + 1}', 'O2-', round(x, 5), round(y, 5), round(z, 5), 1)
              for i, (x, y, z) in enumerate(o)]
    sites += [('O7', 'O2-', round(h + q, 5), round(h + q, 5), round(h + q, 5), w)]
    return cif('kw', (a,) * 3 + (90,) * 3, 'P 1', sites, [('K1+', 1), ('O2-', -2)])


def test_a_bond_between_alternatives_does_not_condemn(tmp_path):
    # 0.35 and 0.60 can be filled one at a time (COD 4315582). 0.65 and 0.60
    # cannot, but are together in as little as 25% of cells: flagged (#116).
    # 0.75 and 0.60, 35%, are not excused: K-O at 1.50 A is under G1's floor
    r = run(tmp_path, k_and_water(0.35, 0.60), name='a.cif')
    assert (r.tier, r.code, r.reason) == (
        'FLAG', 'M11', 'bond_between_alternatives'), (r.code, r.evidence)
    assert 'K1-O7 1.500 A' in r.evidence
    r = run(tmp_path, k_and_water(0.65, 0.60), name='b.cif')
    assert r.tier not in ('EXPUNGE', 'ACCEPT'), (r.code, r.evidence)
    r = run(tmp_path, k_and_water(0.75, 0.60), name='c.cif')
    assert (r.tier, r.code) == ('EXPUNGE', 'G1'), (r.code, r.evidence)


def test_a_minority_species_is_flagged_for_the_main_ones_bonds(tmp_path):
    # Ca at 0.05 on Mg's position, 1.95 A from O: short for Ca, ordinary for Mg
    r = run(tmp_path, cif('mgo', (3.90,) * 3 + (90,) * 3, 'F m -3 m',
                          [('Mg1', 'Mg2+', 0, 0, 0, 0.95), ('Ca1', 'Ca2+', 0, 0, 0, 0.05), OX],
                          [('Mg2+', 2), ('Ca2+', 2), ('O2-', -2)]))
    assert (r.tier, r.code, r.reason) == (
        'FLAG', 'M8', 'minority_contact_short'), (r.code, r.evidence)


def test_a_hydrogen_on_a_split_water_does_not_make_it_a_clash(tmp_path):
    # two half-water positions 1.0 A apart, a hydrogen written on each: the
    # oxygens sum to 1.00, so they are alternatives whatever the hydrogens do
    r = run(tmp_path, cif('split_w', (6.0,) * 3 + (90,) * 3, 'P 1',
                          [('Ba1', 'Ba2+', 0, 0, 0, 1),
                           ('O1', 'O2-', 0.5, 0.5, 0.4167, 0.5),
                           ('H1', 'H1+', 0.5, 0.5, 0.4167, 1),
                           ('O2', 'O2-', 0.5, 0.5, 0.5833, 0.5),
                           ('H2', 'H1+', 0.5, 0.5, 0.5833, 1)],
                          [('Ba2+', 2), ('O2-', -2), ('H1+', 1)]))
    assert r.code != 'G2', r.evidence


def test_a_hydrogen_written_at_the_oxygen_is_flagged(tmp_path):
    r = run(tmp_path, mgo([MG, OX, ('H1', 'H1+', 0.5, 0.5, 0.5, 1)]))
    assert (r.tier, r.code) == ('FLAG', 'M11'), (r.code, r.evidence)
    assert 'H1 written at the position of O1' in r.evidence


# ---- 2.0.49: a dopant on a mobile ion's position (#50) ----------------------
def test_a_dopant_on_a_mobile_ion_position_is_read_as_mobile(tmp_path):
    # Na1 0.60 beside 2d shared by Na2 0.60 and Ca2 0.10: the Na alone
    # over-fill the pair, and the Ca is less than that over-fill
    r = run(tmp_path, p2(0.60, 0.60, [('Ca2', 'Ca2+', 0.66667, 0.33333, 0.25, 0.10)]))
    assert (r.tier, r.code) == ('FLAG', 'M11'), r.evidence
    assert 'Ca2 at 0.100 set aside' in r.evidence


def test_more_dopant_than_the_mobile_over_fill_is_still_expunged(tmp_path):
    r = run(tmp_path, p2(0.50, 0.55, [('Ca2', 'Ca2+', 0.66667, 0.33333, 0.25, 0.25)]))
    assert (r.tier, r.code) == ('EXPUNGE', 'G5'), r.evidence


def test_the_dopant_reading_has_its_own_reason(tmp_path):
    r = run(tmp_path, p2(0.60, 0.60, [('Ca2', 'Ca2+', 0.66667, 0.33333, 0.25, 0.10)]))
    assert r.reason == 'dopant_beside_mobile_ions', r.reason
    assert r.evidence.endswith('read as the dopant only where its neighbour is empty')


def test_a_dopant_is_released_where_the_mobile_ions_clear_their_own_floor(tmp_path):
    # decided for 2.0.49: with a = 3.81 A the Na pair is 2.20 A apart, above
    # the 2.00 A monovalent floor, and Ca2-Na1 below the 2.40 A Ca floor.
    # (a), (b) and (c) hold, so the Ca is read as sitting only where Na1 is
    # empty, although the Na themselves are never M11 here
    txt = cif('p2w', (3.81, 3.81, 10.9, 90, 90, 120), 'P 63/m m c',
              [('Co1', 'Co3+', 0, 0, 0, 1), ('O1', 'O2-', 0.33333, 0.66667, 0.0925, 1),
               ('Na1', 'Na1+', 0, 0, 0.25, 0.6), ('Na2', 'Na1+', 0.66667, 0.33333, 0.25, 0.6),
               ('Ca2', 'Ca2+', 0.66667, 0.33333, 0.25, 0.10)],
              [('Na1+', 1), ('Co3+', 3), ('O2-', -2), ('Ca2+', 2)])
    r = run(tmp_path, txt)
    assert (r.tier, r.code, r.reason) == ('FLAG', 'M11', 'dopant_beside_mobile_ions'), r.evidence
    # the pair is named from either end, as the scan meets it first
    assert any(f'{a}-{b} 2.200 A, floor 2.40 A' in r.evidence
               for a, b in (('Ca2', 'Na1'), ('Na1', 'Ca2'))), r.evidence


@pytest.mark.parametrize('na1', [1.0, 0.95])
def test_a_dopant_beside_a_full_or_nearly_full_position_is_expunged(tmp_path, na1):
    # Na1 full, or at 0.95 with 0.10 of Ca beside it: the Ca cannot sit only
    # where Na1 is absent, (a)
    r = run(tmp_path, p2(na1, 0.30, [('Ca2', 'Ca2+', 0.66667, 0.33333, 0.25, 0.10)]))
    assert (r.tier, r.code) == ('EXPUNGE', 'G5'), r.evidence
    assert 'set aside' not in r.evidence


def test_a_dopant_that_cannot_avoid_its_neighbour_is_expunged(tmp_path):
    # (b) and (c) hold, (a) does not: Na1 0.90, and 0.15 of Ca with it is 1.05
    r = run(tmp_path, p2(0.90, 0.40, [('Ca2', 'Ca2+', 0.66667, 0.33333, 0.25, 0.15)]))
    assert (r.tier, r.code) == ('EXPUNGE', 'G5'), r.evidence
    assert 'set aside' not in r.evidence


def test_h_beside_the_dopant_counts_with_the_mobile_ions(tmp_path):
    # Na2 0.30, H2 0.30 and Ca2 0.10 on 2d beside Na1 0.60: with H the
    # monovalent ions over-fill the pair by 0.20, without it they do not
    r = run(tmp_path, p2(0.60, 0.30, [('Ca2', 'Ca2+', 0.66667, 0.33333, 0.25, 0.10),
                                      ('H2', 'H1+', 0.66667, 0.33333, 0.25, 0.30)],
                         [('H1+', 1)]))
    assert (r.tier, r.code) == ('FLAG', 'M11'), r.evidence
    assert 'over-fill of 0.200 against 0.100 of dopant' in r.evidence


def test_h_on_the_neighbouring_position_counts_with_the_mobile_ions(tmp_path):
    # the pytest twin of VALIDATE_PARSING test 48
    r = run(tmp_path, p2(0.40, 0.50, [('Ca2', 'Ca2+', 0.66667, 0.33333, 0.25, 0.10),
                                      ('H1', 'H1+', 0, 0, 0.25, 0.25)],
                         [('H1+', 1)]))
    assert (r.tier, r.code) == ('FLAG', 'M11'), r.evidence
    assert 'Ca2 at 0.100 set aside' in r.evidence


@pytest.mark.parametrize('sites, key, words', [
    ('overfill', 'position_overfilled', 'cannot hold more than one atom'),
    ('dopant', 'dopant_beside_mobile_ions', 'where its neighbour is empty')])
def test_the_new_reasons_have_their_own_sentences(tmp_path, sites, key, words):
    from eir.explain import explain
    text = (mgo([MG, OX, ('O2', 'O2-', 0.5, 0.5, 0.5, 1)]) if sites == 'overfill'
            else p2(0.60, 0.60, [('Ca2', 'Ca2+', 0.66667, 0.33333, 0.25, 0.10)]))
    r = run(tmp_path, text)
    e = explain(r)
    assert e['reason_key'] == key
    assert words in e['reason'], e['reason']


# ---- 2.0.50: estimated bond lengths (#11) ------------------------------

def rocksalt_ni3(a):
    return cif('nio', (a, a, a, 90, 90, 90), 'F m -3 m',
               [('Ni1', 'Ni3+', 0, 0, 0, 1), ('O1', 'O2-', 0.5, 0.5, 0.5, 1)],
               [('Ni3+', 3), ('O2-', -2)])


def test_a_sulfide_is_judged_against_a_shannon_estimate(tmp_path):
    zns = cif('zns', (5.41, 5.41, 5.41, 90, 90, 90), 'F -4 3 m',
              [('Zn1', 'Zn2+', 0, 0, 0, 1), ('S1', 'S2-', 0.25, 0.25, 0.25, 1)],
              [('Zn2+', 2), ('S2-', -2)])
    r = run(tmp_path, zns)
    assert (r.tier, r.code, r.reason) == ('FLAG', 'M13', 'bond_lengths_estimated'), r.evidence
    # Zn(2+) at CN 4 (0.60 A) and S(2-) at Shannon's only CN, 6 (1.84 A); #64
    assert 'against 2.440 A estimated from Shannon radii' in r.evidence


def test_ni3_is_interpolated_between_measured_valences(tmp_path):
    r = run(tmp_path, rocksalt_ni3(3.94))
    assert (r.tier, r.code) == ('FLAG', 'M13'), r.evidence
    assert 'by interpolating between Ni(2) and Ni(4)' in r.evidence


def test_a_polyhedron_off_its_estimate_is_flagged_not_expunged(tmp_path):
    r = run(tmp_path, rocksalt_ni3(5.0))
    assert (r.tier, r.code, r.reason) == ('FLAG', 'M14', 'polyhedron_size_off_estimate'), r.evidence
    assert 'beyond the 15.7% band' in r.evidence


def sphalerite(a):
    return cif('zns', (a, a, a, 90, 90, 90), 'F -4 3 m',
               [('Zn1', 'Zn2+', 0, 0, 0, 1), ('S1', 'S2-', 0.25, 0.25, 0.25, 1)],
               [('Zn2+', 2), ('S2-', -2)])


def test_each_estimate_carries_its_own_band():
    # #68: Shannon gives N(3+) at CN 6 only, so a CN 2 nitrite borrows it;
    # Fe(6+) is tabulated at CN 4; a sulfide always takes the borrowed band;
    # valence interpolation keeps #11's band
    e = eir.engine
    assert e.expected_bond_length('N', 3, 2, 'O')['band'] == e.ESTIMATE_BAND_BORROWED
    assert e.expected_bond_length('Fe', 6, 4, 'O')['band'] == e.ESTIMATE_BAND_AT_CN
    assert e.expected_bond_length('Zn', 2, 4, 'S')['band'] == e.ESTIMATE_BAND_BORROWED
    assert e.expected_bond_length('Ni', 3, 6, 'O')['band'] == e.ESTIMATE_BAND_VALENCE


def test_a_sulfide_is_judged_on_the_borrowed_band(tmp_path):
    # Zn-S 20% over its estimate of 2.440 A is inside 23.8%; 27% is beyond
    r = run(tmp_path, sphalerite(4 * 2.440 * 1.20 / 3 ** 0.5))
    assert (r.tier, r.code) == ('FLAG', 'M13'), r.evidence
    r = run(tmp_path, sphalerite(4 * 2.440 * 1.27 / 3 ** 0.5), name='y.cif')
    assert (r.tier, r.code) == ('FLAG', 'M14'), r.evidence
    assert 'beyond the 23.8% band' in r.evidence


def rocksalt_vo(a, ox='V2+', v=2):
    return cif('vo', (a, a, a, 90, 90, 90), 'F m -3 m',
               [('V1', ox, 0, 0, 0, 1), ('O1', 'O2-', 0.5, 0.5, 0.5, 1)],
               [(ox, v), ('O2-', -2)])


def test_an_oxide_whose_radius_is_at_the_cn_is_judged_on_the_tight_band(tmp_path):
    # #68: the file holds V(2+) at CN 6, so VO's Shannon sum of 2.190 A
    # carries 5.3%: 3% short is within it, 10% long is beyond it
    r = run(tmp_path, rocksalt_vo(2 * 2.190 * 0.97))
    assert (r.tier, r.code) == ('FLAG', 'M13'), r.evidence
    r = run(tmp_path, rocksalt_vo(2 * 2.190 * 1.10), name='y.cif')
    assert (r.tier, r.code) == ('FLAG', 'M14'), r.evidence
    assert 'beyond the 5.3% band' in r.evidence


def test_a_fractional_valence_takes_the_borrowed_band():
    # #68: the sum is made at the nearest integer valence (V at 2.5 as V(2+)),
    # which the at-the-CN population never tests
    e = eir.engine
    assert e.expected_bond_length('V', 2, 6, 'O')['band'] == e.ESTIMATE_BAND_AT_CN
    assert e.expected_bond_length('V', 2.5, 6, 'O')['band'] == e.ESTIMATE_BAND_BORROWED
    assert e.expected_bond_length('V', 2.5, 6, 'O')['mean'] == e.expected_bond_length('V', 2, 6, 'O')['mean']


def test_estimates_never_extrapolate_in_valence():
    e = eir.engine
    assert e.expected_bond_length('U', 3, 8, 'O')['source'] == 'shannon_additive'
    assert e.expected_bond_length('Ni', 3, 6, 'O')['source'] == 'valence_interpolated_2_4'
    assert e.expected_bond_length('Cd', 2, 6, 'Cl')['source'] == 'shannon_additive'
    assert e.expected_bond_length('Ni', 2, 6, 'O')['tier'] == 1
    # an end extrapolated in CN is not used: Ni(4+) has no CN 4, so Ni(3+)
    # at CN 4 falls to the Shannon sum
    assert e.expected_bond_length('Ni', 4, 4, 'O')['tier'] == 3
    assert e.expected_bond_length('Ni', 3, 4, 'O')['source'] == 'shannon_additive'


def test_the_new_codes_explain_themselves(tmp_path):
    from eir.explain import explain
    x = explain(run(tmp_path, rocksalt_ni3(3.94)))
    assert 'estimate' in x['reason'] and 'cannot' in x['reason'], x['reason']
    y = explain(run(tmp_path, rocksalt_ni3(5.0), name='y.cif'))
    assert 'band' in y['reason'], y['reason']


def test_a_mixed_shell_is_not_judged_on_one_ligand():
    e = eir.engine
    row = {'element': 'S', 'valence': 6, 'cn': 5, 'cn_shannon_min': 4,
           'coords': '(0.1, 0.1, 0.1)', 'bvs': 5.89, 'bvs_percent_diff': -1.8,
           'is_dominant_species': True, 'occupancy': 1.0, 'ligand_types': 'N,O',
           'bl_tier': 4.0, 'bl_source': 'shannon_additive',
           'bl_expected_mean': 1.58, 'avg_bond_length': 3.585,
           'bl_delta_mean': 2.005}
    code, reason, evidence = e.classify_site(row, {'gii_recommended_value': 0.05})
    assert (code, reason) == ('R3', 'mixed_ligand_shell_not_estimated'), evidence
    from eir.explain import _reason_sentence
    words = _reason_sentence(code, reason, row)
    assert 'more than one kind of anion' in words and 'no radius' not in words


def test_an_anion_centred_site_gets_no_estimate():
    e = eir.engine
    assert e.expected_bond_length('N', -3, 4, 'O') is None
    assert e.expected_bond_length('N', 0, 4, 'O') is None


def test_the_coordination_check_takes_the_higher_of_the_two_floors():
    # #72: Shannon lists Zr(4+) at CN 4, Gagne measured Zr(4+)-O from CN 6
    e = eir.engine
    row = {'element': 'Zr', 'valence': 4, 'cn': 4, 'cn_shannon_min': 4,
           'coords': '(0.75, 0.25, 0.75)', 'ligand_types': 'O', 'bvs': 0.823,
           'bvs_percent_diff': -79.4, 'is_dominant_species': True, 'occupancy': 0.9,
           'bl_tier': 1.0}
    code, reason, evidence = e.classify_site(row, {'gii_recommended_value': 3.09})
    assert (code, reason) == ('M17', 'coordination_incomplete'), (code, evidence)
    assert 'below the smallest measured (6)' in evidence
    assert e._measured_cn_min(dict(row, ligand_types='N,O')) is None


def test_the_coordination_floor_falls_back_and_keeps_the_tabulated_label():
    # #72: with no radius-file floor the measured one applies; where the
    # file's floor is as high as Gagne's, the evidence says "tabulated"
    e = eir.engine
    row = {'element': 'Zr', 'valence': 4, 'cn': 4, 'coords': '(0, 0, 0)',
           'ligand_types': 'O', 'bvs': 0.823, 'bvs_percent_diff': -79.4,
           'is_dominant_species': True, 'occupancy': 1.0, 'bl_tier': 1.0}
    g = {'gii_recommended_value': 3.0}
    # with no radius at all the ion is not assessed first (R2)
    assert e.classify_site(dict(row, cn_shannon_min=float('nan')), g)[0] == 'R2'
    code, _, ev = e.classify_site(dict(row, cn_shannon_min=4), g)
    assert code == 'M17' and 'below the smallest measured (6)' in ev, ev
    code, _, ev = e.classify_site(dict(row, cn_shannon_min=6), g)
    assert code == 'M17' and 'below the smallest tabulated (6)' in ev, ev
    assert e._measured_cn_min(dict(row, valence=float('inf'))) is None


# ---- a multiplicity column that holds site-symmetry orders (#98) ----------

def with_multiplicities(text, column):
    """The text with a multiplicity column, one entry per atom site."""
    text = text.replace('_atom_site_occupancy\n',
                        '_atom_site_occupancy\n_atom_site_symmetry_multiplicity\n')
    for label, m in column.items():
        text = re.sub(rf'(?m)^({label} .*)$', rf'\1 {m}', text)
    return text


def perovskite(**column):
    # P m -3 m, 48 operations: Sr, Ti and O make 1, 1 and 3 atoms, so their
    # site-symmetry orders are 48, 48 and 16
    return with_multiplicities(
        cif('sto', (3.905, 3.905, 3.905, 90, 90, 90), 'P m -3 m',
            [('Sr1', 'Sr2+', 0, 0, 0, 1), ('Ti1', 'Ti4+', 0.5, 0.5, 0.5, 1),
             ('O1', 'O2-', 0.5, 0.5, 0, 1)],
            [('Sr2+', 2), ('Ti4+', 4), ('O2-', -2)]), column)


def test_site_symmetry_orders_are_read_as_multiplicities(tmp_path):
    # as SHELXL and OLEX2 wrote them; EXPUNGE (P2) before
    r = run(tmp_path, perovskite(Sr1=48, Ti1=48, O1=16))
    ref = run(tmp_path, perovskite(Sr1=1, Ti1=1, O1=3), name='ref.cif')
    assert r.structure['structure_pgrm_code'] != 'P2'
    assert r.tier == ref.tier
    assert 'site-symmetry orders' in notes(r)
    # everything but the file's name and how it was read is the same
    for column in ref.structure.index:
        if column not in ('filename', 'cif_read_from', 'cif_reading_notes'):
            a, b = r.structure[column], ref.structure[column]
            assert a == b or (a != a and b != b), (column, a, b)


def test_correct_multiplicities_are_left_alone(tmp_path):
    p = tmp_path / 'ref.cif'
    p.write_text(perovskite(Sr1=1, Ti1=1, O1=3))
    rec = eir.engine.read_cif_structures(p)[0]
    assert not rec['changed'] and not rec['notes']


@pytest.mark.parametrize('column', [
    dict(Sr1=48, Ti1=48, O1=12),    # one order wrong
    dict(Sr1=1, Ti1=1, O1=16),      # one order among multiplicities
    dict(Sr1=1, Ti1=1, O1=6),       # a multiplicity the position does not have
])
def test_a_column_that_contradicts_itself_is_still_p2(tmp_path, column):
    r = run(tmp_path, perovskite(**column))
    assert r.structure['structure_pgrm_code'] == 'P2'
    assert 'site-symmetry orders' not in notes(r)


@pytest.mark.parametrize('formula, converted', [('Ca1 Mg2 O2', True),
                                                ('Ca4 Mg2 O2', False),
                                                (None, False)])
def test_one_telling_position_needs_the_formula(tmp_path, formula, converted):
    # P 2/m, 4 operations. Mg and O sit on mirrors, where multiplicity and
    # order are both 2, so only Ca can tell: 4 is its order at the origin,
    # or the multiplicity of a general position it does not occupy
    text = with_multiplicities(
        cif('p2m', (5.1, 3.9, 6.2, 90, 101, 90), 'P 1 2/m 1',
            [('Ca1', 'Ca2+', 0, 0, 0, 1), ('Mg1', 'Mg2+', 0.31, 0.5, 0.27, 1),
             ('O1', 'O2-', 0.36, 0, 0.21, 1)],
            extra=f"_chemical_formula_sum '{formula}'" if formula else ''),
        dict(Ca1=4, Mg1=2, O1=2))
    p = tmp_path / 'p2m.cif'
    p.write_text(text)
    rec = eir.engine.read_cif_structures(p)[0]
    p.write_text(rec['text'])
    p2, _ = eir.engine.site_orbit_check(p)
    assert rec['changed'] is converted and bool(p2) is not converted


def test_a_shared_position_counts_once(tmp_path):
    # Ca and Sr on one position are one piece of evidence, not two
    text = with_multiplicities(
        cif('p2m', (5.1, 3.9, 6.2, 90, 101, 90), 'P 1 2/m 1',
            [('Ca1', 'Ca2+', 0, 0, 0, 0.5), ('Sr1', 'Sr2+', 0, 0, 0, 0.5),
             ('Mg1', 'Mg2+', 0.31, 0.5, 0.27, 1), ('O1', 'O2-', 0.36, 0, 0.21, 1)]),
        dict(Ca1=4, Sr1=4, Mg1=2, O1=2))
    p = tmp_path / 'p2m.cif'
    p.write_text(text)
    assert not eir.engine.read_cif_structures(p)[0]['changed']


def test_a_file_the_reading_stage_copies_keeps_its_uncertainty(tmp_path):
    # any repair will do: here a bond list holding only placeholders. The
    # uncertainty was looked up under the file's own path, not its copy's
    r = run(tmp_path, sno2() + BONDS + 'Sn1 O1 ? ?\n')
    ref = run(tmp_path, sno2(), name='ref.cif')
    assert notes(r) and not notes(ref)
    assert r.structure['gii_sigma'] == ref.structure['gii_sigma'] > 0


# ---- atoms the file says it did not place (#108) -----------------------------
def with_flags(dummy, extra=()):
    """Rutile-type SnO2 with a calc_flag column and one more atom, which the
    file flags as a dummy at -1, -1, -1 as COD files do."""
    rows = ['Sn1 Sn4+ 2 0 0 0 1 d', 'O1 O2- 4 0.3056 0.3056 0 1 d', *extra]
    if dummy:
        rows.append(f'{dummy} 8 -1. -1. -1. 6. dum')
    t = sno2().split('loop_\n_atom_site_label')[0]
    return (t + 'loop_\n_atom_site_label\n_atom_site_type_symbol\n'
            '_atom_site_symmetry_multiplicity\n_atom_site_fract_x\n'
            '_atom_site_fract_y\n_atom_site_fract_z\n_atom_site_occupancy\n'
            '_atom_site_calc_flag\n' + '\n'.join(rows) + '\n')


def test_a_hydrogen_with_no_position_is_left_out_and_said(tmp_path):
    r = run(tmp_path, with_flags('H1 H1+'))
    assert (r.tier, r.code) == ('ACCEPT', '-'), (r.code, r.evidence)
    assert 'left out H1: the file gives no position for it' in notes(r)
    assert tin(r) == pytest.approx(tin(run(tmp_path, sno2(), name='r.cif')), abs=1e-3)


def test_any_other_atom_with_no_position_stops_the_file(tmp_path):
    r = run(tmp_path, with_flags('O2 O2-'))
    assert (r.tier, r.code, r.reason) == ('NOT_ASSESSED', 'R1', 'atoms_not_placed')
    assert 'no position for O2' in r.evidence, r.evidence


def test_a_flag_on_every_atom_says_nothing(tmp_path):
    t = with_flags(None).replace(' 1 d\n', ' 1 dum\n')
    assert t.count('dum') == 2
    assert run(tmp_path, t).tier == 'ACCEPT'
