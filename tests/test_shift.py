"""The half-lattice shift test and G4 (#110)."""
import eir
from test_reading import cif, run

E = eir.engine

ANISO = ('loop_\n_atom_site_aniso_label\n_atom_site_aniso_U_11\n'
         'Sn1 0.01\nO1 0.01\n')
ATOMS = ('loop_\n_atom_site_label\n_atom_site_fract_x\n_atom_site_fract_y\n'
         '_atom_site_fract_z\nSn1 0.0 0.0 0.0\nO1 0.3056 0.3056 0.0\n')


def test_the_shift_is_applied_whichever_loop_comes_first():
    for text in (ATOMS + ANISO, ANISO + ATOMS):
        out, ok = E._shift_cif_text('data_x\n' + text, 'O1', (0.5, 0, 0))
        assert ok and 'O1 0.8056 0.3056 0.0000' in out
        assert 'O1 0.01' in out


def tellurite():
    """Ag2TeO3, COD 1509697 (Mater. Res. Bull. 15 (1980) 431). Tellurium has
    three short bonds and three long: a lone pair, not a wrong position."""
    return cif('ag2teo3', (7.004, 10.547, 4.917, 90, 91.44, 90), 'P 1 21/a 1',
               [('O3', 'O2-', 0.134, 0.1014, 0.633, 1),
                ('O2', 'O2-', 0.178, 0.4556, 0.755, 1),
                ('Te1', 'Te4+', 0.14948, 0.09048, 0.2528, 1),
                ('Ag2', 'Ag1+', 0.4021, 0.2456, 0.7487, 1),
                ('O1', 'O2-', 0.329, 0.2208, 0.219, 1),
                ('Ag1', 'Ag1+', 0.1316, 0.4166, 0.2505, 1)],
               [('Te4+', 4), ('Ag1+', 1), ('O2-', -2)])


def test_a_lone_pair_is_not_a_misplaced_cation(tmp_path):
    r = run(tmp_path, tellurite())
    te = r.sites[r.sites['element'] == 'Te'].iloc[0]
    assert te['shift_verdict'] == 'NOT supported', te['shift_evidence']
    assert r.tier != 'EXPUNGE', (r.code, r.evidence)


def test_an_untested_shift_is_flagged_not_expunged():
    row = {'coords': '(0, 0, 0)', 'element': 'S', 'valence': 6, 'cn': 4,
           'occupancy': 1.0, 'bvs': 6.0, 'bvs_percent_diff': 0.0,
           'bl_tier': 1.0, 'bl_n': 100, 'cn_shannon_min': 4,
           'min_bond_length': 1.47, 'contact_above_floor': True,
           'is_dominant_species': True, 'proposed_shift': '0.5,0,0',
           'shift_shell_spread': 1.9, 'proposed_spread': 1.1,
           'shift_verdict': 'not tested: site not found in CIF'}
    got = E.classify_site(row, {'gii_recommended_value': 0.05})
    assert got[:2] == ('M7', 'split_shell_not_tested'), got
    assert 'not tested' in got[2]
