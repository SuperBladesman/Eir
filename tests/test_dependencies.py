"""The declared gemmi floor is one Eir can run on (#96).

Eir sets SmallStructure.spacegroup when a CIF gives the space group only by
its International Tables number. gemmi 0.6.x has no setter for it, so an
install that met the old floor (0.6.5) could not import the engine.
"""
import re
import tomllib
from pathlib import Path

import gemmi

ROOT = Path(__file__).resolve().parents[1]
OLDEST_TESTED = (0, 7, 5)


def _floor(spec):
    m = re.fullmatch(r'gemmi\s*>=\s*([0-9.]+)', spec.strip())
    assert m, f'unexpected gemmi requirement: {spec!r}'
    return tuple(int(x) for x in m.group(1).split('.'))


def _pyproject_floor():
    deps = tomllib.loads((ROOT / 'pyproject.toml').read_text(encoding='utf-8'))['project']['dependencies']
    return _floor(next(d for d in deps if d.startswith('gemmi')))


def _requirements_floor():
    for line in (ROOT / 'requirements.txt').read_text(encoding='utf-8').splitlines():
        if line.startswith('gemmi'):
            return _floor(line.split('#')[0])
    raise AssertionError('requirements.txt does not list gemmi')


def test_gemmi_floor_is_the_oldest_tested():
    assert _pyproject_floor() >= OLDEST_TESTED


def test_requirements_and_pyproject_agree_on_gemmi():
    assert _requirements_floor() == _pyproject_floor()


def test_installed_gemmi_can_set_the_space_group():
    st = gemmi.SmallStructure()
    st.spacegroup = gemmi.find_spacegroup_by_number(225)
    assert st.spacegroup.hm == 'F m -3 m'
