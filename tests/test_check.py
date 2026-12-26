"""eir.check on the example structures."""
import pytest

import eir


def test_accept(examples):
    r = eir.check(examples / 'MgO.cif')
    assert r.tier == 'ACCEPT'
    assert r.code == '-'
    name, value, sigma = r.quote
    assert name == 'gii'
    assert 0 < value < 0.2
    assert 'Nothing wrong found' in r.verdict()
    assert r.run.notes == []        # engine 2.0.46 runs files with no ICSD code


def test_missing_bonds_are_flagged(examples):
    # Only the identity operator: the symmetry is never expanded, Ti is left
    # with two oxygens and Sr with four. Expunged on G7 until #116; missing
    # atoms are doubt about the model, so it is FLAG on M17.
    p = examples / 'SrTiO3_refined.cif'
    p.write_text(p.read_text().replace(
        '_space_group_IT_number 221\n',
        '_space_group_IT_number 221\nloop_\n_space_group_symop_operation_xyz\n'
        'x,y,z\n'))
    r = eir.check(p, oxidation_states={'Sr': 2, 'Ti': 4, 'O': -2})
    assert (r.tier, r.code) == ('FLAG', 'M17')
    x = r.explanation()
    assert 'coordination' in x['failed_screens']
    assert x['screen_note'] is None         # the screen decided the verdict
    assert 'bonds are missing' in r.verdict()


def test_oxidation_states_from_argument(examples):
    r = eir.check(examples / 'SrTiO3_refined.cif',
                  oxidation_states={'Sr': 2, 'Ti': 4, 'O': -2})
    assert r.tier == 'ACCEPT'
    assert set(r.sites['element']) == {'Sr', 'Ti'}


def test_unstated_valences_are_assumed_and_flagged(examples):
    # #67: Eir no longer stops to ask. The file states no valences, so Sr and
    # Ti are summed at the first of their usual valences, Ti at +3, and the
    # entry is FLAG (M15), with the formula's sum at those valences.
    r = eir.check(examples / 'SrTiO3_refined.cif')
    assert (r.tier, r.code) == ('FLAG', 'M15')
    assert 'Ti taken as +3' in r.evidence and 'sums to -1' in r.evidence
    assert set(r.sites['pgrm_code']) == {'M15'}
    assert 'neither certify nor condemn' in r.explanation()['reason']


def test_config_json_beside_the_cif(examples):
    (examples / 'config.json').write_text('{"Sr": 2, "Ti": 4, "O": -2}')
    r = eir.check(examples / 'SrTiO3_refined.cif')
    assert r.tier == 'ACCEPT'


def test_expunge(examples):
    r = eir.check(examples / 'MgO_wrong_cell.cif')
    assert r.tier == 'EXPUNGE'
    assert r.code == 'G6'
    assert r.reason == 'polyhedron_below_measured_size'
    assert 'mean bond 1.650 A against a measured mean of 2.089 A' in r.evidence
    x = r.explanation()
    assert 'every bond' in x['reason']
    assert x['quote']['status'] == 'withheld'
    assert 'Do not quote' in r.verdict()


def test_unreadable(tmp_path):
    p = tmp_path / 'broken.cif'
    p.write_text('data_broken\n_cell_length_a 5.0\nthis is not a cif\n')
    r = eir.check(p)
    assert not r.readable
    assert r.tier == 'EXPUNGE'
    assert 'could not read' in r.verdict()


def test_repeat_runs_agree(examples):
    a = eir.check(examples / 'MgO_wrong_cell.cif')
    eir.check(examples / 'MgO.cif')
    b = eir.check(examples / 'MgO_wrong_cell.cif')
    assert a.sites.equals(b.sites)


def test_missing_file(tmp_path):
    with pytest.raises(eir.EirError):
        eir.check(tmp_path / 'nope.cif')


def test_keep_outputs(examples, tmp_path):
    out = tmp_path / 'kept'
    eir.check(examples / 'MgO.cif', output_dir=out)
    assert list(out.glob('eir_batch_results_*_quality.csv'))
    assert list(out.glob('eir_batch_results_*_structures.csv'))
