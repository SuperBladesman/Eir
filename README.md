# Eir

**Bond valence screening of crystal structures, with an integrity verdict.**

[![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)
[![Paper: Dalton Trans. 2026](https://img.shields.io/badge/paper-Dalton%20Trans.%202026%2C%2055%2C%202868-informational.svg)](https://doi.org/10.1039/D5DT03003J)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)
![Version 2.0.51](https://img.shields.io/badge/version-2.0.51-green.svg)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24138853.svg)](https://doi.org/10.5281/zenodo.24138853)

Eir reads a folder of CIF files and asks two questions of each structure:

1. **Can this entry be assessed at all?** Can the file be read, can the atoms be where it says, is there reference data, and is the deposited model unambiguous?
2. **If so, what does the bond valence model say?**

The order matters. A bond valence sum is computed from bond lengths, so a length that cannot be right makes every number built on it meaningless, and often good-looking. ICSD 85235 (TbCrO₃) has a chromium octahedron within 0.0004 Å of the mean of every measured Cr³⁺–O bond, a global instability index (GII) of 0.0047, and two oxygens 2.191 Å apart against a family median of 2.750 Å. Judged on its chemistry it is the best structure in a 938-entry perovskite set; judged on its geometry it is impossible.

Eir was written to screen the Inorganic Crystal Structure Database (ICSD) at scale. Version 1.2 accompanied the rock salt study in *Dalton Transactions* (2026). The current version, 2.0.51, comes from a rebuild that checks the geometry before it reads the chemistry.

**[Alin](https://superbladesman.github.io/Alin/)**, Eir's companion, works one ion or one site at a time: Shannon's radii against measured bond lengths, every published bond valence parameter set with the one Eir uses marked, and calculators that say which values they used. Its audit of the reference data found the errors fixed in 2.0.51.

## What Eir checks

Four facets, asked in order; the first failure stops the assessment. Two Reference questions come early, because otherwise the geometry gates would judge Eir's misreading rather than the file: R7 (Eir has not read the file's symmetry) is asked before everything, and R5 (a coordination compound) before G.

| | Facet | Asks | On failure |
|---|---|---|---|
| **P** | Parse | Can the file be read? | EXPUNGE |
| **G** | Geometry | Can the atoms be where the file puts them? | EXPUNGE |
| **R** | Reference | Is there reference data, and a structure Eir's model can describe? | NOT_ASSESSED |
| **M** | Model | Is the deposited description unambiguous? | FLAG |

EXPUNGE means that what the file describes is physically implausible: it cannot be read as one structure, or its atoms cannot be where it puts them. No bond valence result from it should be quoted. Doubt about the chemistry, a valence or the bonding is FLAG, not EXPUNGE (#116). NOT_ASSESSED means part of the analysis is missing, not wrong, or that Eir cannot assess the structure at all (a coordination compound, anions bonded to each other, a setting it cannot read). FLAG means the analysis stands, with the ambiguity named. A structure that passes all four is ACCEPT, or one of three named caveat tiers: ACCEPT_HOMOVALENT and ACCEPT_HETEROVALENT for shared sites, and ACCEPT_IMPRECISE where the deposited uncertainties make the index imprecise.

`structure_pgrm_tier` holds the verdict, `pgrm_reason` what failed, and `pgrm_evidence` the measurement that decided it.

These gates replace and contain the six-type failure taxonomy of the *Dalton Transactions* paper (Type 2 → R1, 3 → M1, 4 → M3, 5 → M2, 6A → M6, 7 → M4). What they add is the G facet. The taxonomy was derived on rock salts, where every atom sits on a special position and a coordinate error is impossible by construction; in every family with positional freedom, geometry faults dominate.

Seven independent geometry screens feed the G and M facets, reported separately because they see different things:

| Screen | What it sees |
|---|---|
| Radii ratio | Shortest cation–anion contact against the Shannon radii |
| Bond-valence distance | The same contact against the ion's own parameters |
| Anion–anion packing | Two anions closer than their electron clouds allow |
| Cation–cation packing | The same for the cation sublattice |
| Coordination | Whether bonds are missing, rather than too short |
| Half-lattice shift | Whether a cation sits on the wrong origin |
| Position occupancy | Labels written at one position that together fill it more than once |

The shift screen proposes and never corrects. Each proposal is applied to a copy of the CIF and the whole analysis re-run, so `cation_on_wrong_origin` means the hypothesis was tested and held.

## Getting started

You need Python 3.11 or later. Eir is tested with Python 3.11 to 3.13 and pandas 2 and 3 on Linux, and with Python 3.13 and pandas 3 on Windows and macOS.

```bash
git clone https://github.com/SuperBladesman/Eir.git
cd Eir
pip install .
```

That installs Eir and keeps the three example structures in `examples/`. To install Eir alone, without them, `pip install "git+https://github.com/SuperBladesman/Eir.git"` does it.

### Check one structure

From the `Eir` folder:

```bash
eir check examples/MgO.cif
```

```
MgO.cif  ·  Mg O  ·  F m -3 m

  ACCEPT               Nothing wrong found
  Bond valence         Quote GII = 0.049 ± 0.000 v.u.

  Report               examples/MgO.eir.html
```

The verdict comes first, in plain English, then the number to quote. Beside the CIF Eir writes a one-page report: the verdict and what decided it, the four facets, the seven geometry screens, every site against the bond lengths measured for that ion, and a drawing of each coordination polyhedron.

Most Rietveld programs write element symbols without charges. Where a file states no usable oxidation state for an element (no charge, or ICSD's `0+`), Eir does not stop: it sums the element at the first of its usual valences in `Data/common_oxidation_states.json` with the sign its role needs (they are listed lowest first, so Ti is taken as +3, the S of a sulfate as +6 and the N of a nitrate as +3), and flags every cation site summed that way (FLAG, M15), naming the valence and, where the file gives a formula, what the formula sums to at the valences assumed. Such a structure is never certified. A check that reads only distances can still expunge it, but not one that rests on the assumed valence (G6's shortest bond, outside the alkali metals and alkaline earths). An element with no usual valence listed (Np, Pu, Am, Ra, Po among them) is NOT_ASSESSED (R1), and a noble gas with no stated valence is left out, as a guest rather than an ion. For a full verdict, give them with `--ox`, or put a `config.json` beside the file:

```bash
eir check refined.cif --ox Na=1,Ni=2,Mn=4,O=-2
```

Try it on the constructed structures in [examples/](examples/): `MgO.cif` passes, `MgO_wrong_cell.cif` carries a lattice parameter as a transcription error might, and `SrTiO3_refined.cif` states no valences: with `--ox Sr=2,Ti=4,O=-2` it passes, and without it it is FLAG (M15), because Eir takes Ti as +3, its first usual valence, at which the formula sums to −1.

### From Python

```python
import eir

r = eir.check('examples/SrTiO3_refined.cif', oxidation_states={'Sr': 2, 'Ti': 4, 'O': -2})
r.tier, r.code                 # ('ACCEPT', '-')
r.quote                        # ('gii', 0.1774, 0.00033): the index to quote, its value, its sigma
print(r.verdict())
r.write_report()               # examples/SrTiO3_refined.eir.html; in Jupyter, r on its own shows it
```

### A folder of CIFs

```bash
eir batch my_cifs/ --reports
```

This runs the same pipeline as the notebook, on every CIF in the folder, and writes the same `outputs/` folder inside it (below), with one report per structure in `outputs/reports/` if asked. From Python, `eir.check_folder('my_cifs/')` returns the per-site and per-structure tables.

### Check the installation

```bash
eir validate
```

runs the 44 tests against structures whose answers are known by hand, the 21 gate tests, the 10 coordination-shell tests, the six tests of the two Fd-3m settings, the 57 parsing tests (type symbols, labels, bond lists, data blocks and symmetry as other programs write them, polyanions, molecular carbon, anions, hydrogen, halogens stated positive, alternative positions, the lithium floor, mobile ions, labels written at one position, dopants on mobile-ion positions, a file with no site to assess, estimated bond lengths, parameters with the valence unstated, site-symmetry orders in the multiplicity column) and the structural self-check. Run it again after changing anything.

### The notebook

`Eir.ipynb` is the source of the engine, and still runs as before:

```bash
git clone https://github.com/SuperBladesman/Eir.git
cd Eir
pip install -r requirements.txt jupyterlab
jupyter lab Eir.ipynb
```

1. **Run the cells from the top.** Eir reads its reference tables from `Data/`, so start Jupyter in the repository folder.
2. **Check the installation.** CELL 6 runs `VALIDATE()`. It raises if any test fails.
3. **Point it at your CIFs.** CELL 9 asks for a folder and processes every CIF in it. Oxidation states come from the CIF itself or from a `config.json` in that folder; where neither gives one, the element's first usual valence is taken and the site flagged (M15), as in the package:

   ```json
   {"Na": 1, "Ni": 2, "Mn": 4, "O": -2}
   ```

4. **Post-process.** CELLS 10 to 15 add provenance, coordination quality and the integrity gates, the per-structure table, triage, the shift tests, figures and the summary report. CELLS 16 and 17 look at one structure, or one family, in detail.

The package runs the notebook's own cells, and gives its results file for file. [docs/PACKAGE.md](docs/PACKAGE.md) explains how, lists everything the package does differently, and describes how the two were compared.

ICSD CIFs work as downloaded. Eir repairs the common faults in ICSD exports (non-ASCII bytes, reverse rhombohedral settings, symmetry given only as a space group number) before it parses anything.

## What a run produces

Results are written to an `outputs/` folder inside the CIF folder:

```
outputs/
  eir_batch_results_v<version>_<stamp>.csv      per site, raw
  ..._quality.csv                               per site, screened
  ..._structures.csv                            one row per structure
  eir_batch_failed_v<version>_<stamp>.csv       files not read or assessed, with reasons
  eir_summary.txt                               the narrative summary
  eir_shift_test_<stamp>.csv + shifted_cifs/    the audit trail for proposed shifts
  eir_screens, eir_gii, eir_cation_anion,
  eir_gii_vs_wagii (.pdf and .png)              figures
  latest.txt                                    which run is the newest
  reports/<name>.eir.html                       one page per structure (--reports)
```

`_structures.csv` filtered to `structure_pgrm_tier == 'EXPUNGE'` is the list of reportable errors. Each row carries the ICSD code, year, journal, reason and measurement.

## Reading the results

- **The tiers are integrity gates, not a bond valence pass or fail.** No gate fires on the GII, and ACCEPT structures can carry a high one. If the question is whether structures "fail BVS", choose a GII criterion and apply it to the ACCEPT tiers.
- **Quote `gii_recommended_value`.** Eir reports three instability indices: `gii` weights every site equally, `wagii` weights by occupancy, and `gii_site_averaged` combines the sums on a shared site first. They agree whenever every cation site carries the same occupancy. `gii_recommended` names the right one for each structure, and the summary states the choice for the dataset.
- **The GII is cation-only.**
- **ACCEPT_HETEROVALENT means a valence span of 2 or more on one position**, so Y³⁺/Zr⁴⁺ and Gd³⁺/Ce⁴⁺ count as homovalent.
- **GII thresholds depend on the family.** The often-quoted 0.20 v.u. comes from simple ordered structures; spinels and many perovskites routinely exceed it while being perfectly stable. Read the number against the family, and always beside the tier.
- **Parameters:** Gagné and Hawthorne (2015), with Brown (2020) as fallback, Chen and Adams (2017, softNC1) where Brown has nothing published, Gilson and Burns (2021) for Np⁴⁺–O, and, for an element with one valence, Brese and O'Keeffe's (1991) rows that Brown lists with the valence unstated, where nothing else gives the pair; not Brown and Altermatt (1985). This matters for any comparison with published GII values. Every entry traces to a published row at the anion charge Eir uses (or, for 127 pairs no published source covers, to Brown's own or Hu's unpublished values); `tools/audit_bv_table.py` checks it. Before 2.0.46, 52 entries did not, among them V²⁺–O, Yb²⁺–O, Ni³⁺–O, Pr⁴⁺–O and the actinide oxides; [Data/README.md](Data/README.md) lists what changed.
- **Every named threshold says where its value comes from** in the comment beside it: a reference, a calculation shown, a measurement on named data, or, for a value set by hand, what has since been checked about it. Where there is none, the comment says `UNSOURCED`. Those reviewed for 2.0.47 say which in one word: SOURCED, DERIVED, MEASURED, CHOSEN or UNSOURCED. Every inline cut-off that can move a verdict is now named in the same way; what is still written inline is numerical tolerances, display settings and the legacy error-type labels. Configuration settings are not thresholds in this sense.

## Reference data

`Data/` holds the five tables Eir reads: bond valence parameters, Gagné's measured bond lengths, Shannon radii, common oxidation states and element categories. [Data/README.md](Data/README.md) gives the source of each. [Alin](https://superbladesman.github.io/Alin/) shows them ion by ion, with the audit that checked them ([source](https://github.com/SuperBladesman/Alin)).

## Versions

The current release is engine **2.0.51**, packaged as **eir-bvs 2.2.0**. eir-bvs 2.1.0 added the command line, the Python interface and the report. Every surviving version is tagged, from `v1.0` (December 2025) onwards, and [CHANGELOG.md](CHANGELOG.md) describes each one. To install a particular release rather than the latest code, name its tag:

```bash
pip install "git+https://github.com/SuperBladesman/Eir.git@v2.0.51"
```

To reproduce the rock salt study, use the version that accompanied it:

```bash
git checkout v1.2
```

The machine-readable results of that study are in [paper_data/](paper_data/). From 1.7.4 the GII follows the published root-mean-square definition; the 1.7.4 entry in the changelog describes the index reported before that, which Eir still reports as `gii_legacy`.

The history in this repository was rebuilt in 2026 from dated copies of every version. [docs/HISTORY.md](docs/HISTORY.md) explains how, and lists what is missing.

## Known limitations

- Some structures are NOT_ASSESSED for what they are rather than for a fault: coordination compounds with carbonyl, nitrosyl, cyanide or nitro ligands (R5), whose bonding the ionic model cannot describe; cations bonded to a homopolar anion unit (R8: a peroxide or superoxide O–O, a disulfide or polysulfide S–S, Se–Se, Te–Te, an azide or diazenide N–N), whose parameters describe the single ion, not the unit; files in a space-group setting gemmi does not know by its symbol, where the operations the file lists are not the group Eir would read (R7); and structures whose reported index the checks cannot rebuild from the site table (R6). Read none of these as a judgement on the entry.
- A coordinate a little off its special position, beyond its own rounding and uncertainty, is FLAG (M12): Eir reads the special position the stated multiplicity names. ICSD 213392 is one. Where the coordinates and multiplicity describe different structures, the entry is EXPUNGE (P2), as ICSD 38769 is.
- The packing gates (G2, G5) leave out positions refined to zero occupancy and any pair of positions the model can fill one at a time, whose occupancies sum to one or less. Where a close pair's occupancies sum to 1.30 or more, the model puts both atoms there in at least 30% of cells, and the gate stands. Between 1 and 1.30 the pair is within the error of refined occupancies, or ordinary disorder, and the entry is FLAG (M11) (`TOGETHER_MIN`, chosen; #116). G1 and G6, which judge a site's shortest bond, ask the same of it. A contact between positions never filled together is FLAG (M11), and one to a minority species, at a position another species sizes, is FLAG (M8) (#102). Positions closer than 0.80 Å are one split atom, so there the occupancies of all of them are totalled. A single position is judged the same way, whether two or more labels fill it or one label has an occupancy above 1: EXPUNGE from 1.30, FLAG below (#118, #120). Where two species share a position, only what is too close to the neighbour in question is counted.
- The distances the packing gates use are limits on what is usual, and sound structures come close to them, so a contact between the usual and the implausible is FLAG (M16) rather than EXPUNGE. Two cations closer than 0.70 of the sum of their covalent radii are expunged below 2.40 Å (2.20 Å where one position is partly empty), and others below 2.20 Å. Three kinds of pair go lower: two that could be bonded, to 0.85 of that sum, neither being an alkali or alkaline earth metal; two of Mo, Tc, W, Re and Os below their highest valence, which make multiple bonds, to 0.65; and two of Li, Be and B, to 2.05 Å. The multiple bonds of V and Cr, 1.73 Å and up, would be expunged. Two monovalent cations have one limit, 2.00 Å. Two B or Be atoms that share a corner are clear from 2.25 Å. Two anions of N, O or F are expunged below 2.10 Å and flagged from there to 2.35 Å, except that from 2.10 to 2.20 Å they are still expunged where a small cation holds both at an angle almost no structure Eir accepts has, or where the cations are far over-bonded, as in a cell that is too small (#120). Other pairs of anions are expunged below 2.35 Å, with these exceptions, which are flagged: an O–O, F–F or O–F edge down to 2.00 Å whose angle at a small cation is one that sound structures reach; a pair with hydrogen in it; and a pair at the length of a bond between the two (O–O 1.15 to 1.65 Å, down to 1.05 in a dioxygenyl ion bonded to nothing else and up to 2.00 in a peroxide on an actinide, N–O 1.10 to 1.50, N–N 1.03 to 1.50, P–P from 2.10, S–S from 1.90, Se–Se from 2.20, and 0.80 to 1.05 of the covalent radii for other unlike pairs), or bonded to one and the same anion. That last kind may be a peroxide written as two oxides, a sulfate whose S is written as a sulfide, or a misplaced atom, and the distance cannot say which (#106, #116).
- Where the clash is between water, ammonium or loose ions, or one of them and an anion of the compound, the entry is FLAG (M16): the compound around them is not in doubt (#120). Eir takes an O or N for a guest where nothing but hydrogen, alkali, alkaline earth or rare earth metals, Tl or Ag is bonded to it and those give it under 0.5 v.u. It cannot see every guest: a hydrate whose file has no hydrogen and only the one water that clashes is still expunged, and so is one whose framework is refined so poorly that a cation seems to have lost a ligand. In a crystal with water a loose ion on an anion of the compound itself is FLAG too.
- G1 expunges a cation–anion contact below 1.20 Å (N–O 1.05 Å), or below 0.60 of the sum of the two covalent radii where that is more. G6 expunges a bond more than 15% shorter than any measured for the element at that coordination, or, for a bond to oxygen, at any coordination and valence (not asked of Am, Cm and Tc; #120), and flags one 10 to 15% shorter than any measured for the ion (M8). It also expunges a full site whose bonds are on average more than 15% shorter than the mean measured for that element at that coordination, whatever its valence: a cell or a coordinate that is wrong. It says nothing where one of the element's valences has not been measured at that coordination, where a ligand position is partly filled, or where the file states a high pressure in `_diffrn_ambient_pressure` (#116).
- A site missing bonds is FLAG (M17). Until #116 it was expunged (G7), but a count of neighbours cannot show that an atom is in the wrong place. Its coordination floor is the larger of the smallest CN in the radius file and the smallest Gagné measured for the ion and ligand, so it no longer falls when the radius file reaches lower, for ions Gagné measured bonded to O or N.
- Homopolar anion units are found by distance and charge: two atoms of one anion element inside the pair's bond window (O–O 1.20 to 1.60 Å, S–S 1.95 to 2.30, Se–Se 2.25 to 2.60, Te–Te 2.65 to 3.00, N–N 1.08 to 1.30), at any occupancy, where the file states a charge for at least one of the two atoms and every charge it states is −1 or a fraction between −1 and 0, or the formula is at least 35% short of positive charge (anions at their ordinary charges, cations at the valence Eir assigns, each atom counted by the multiplicity the file states) and the model holds every element the formula names (a hydrate whose H are not located would otherwise read as anion-rich). A file that types pyrite as Fe(4+) and S(2−) balances, so its S–S bond is no unit and is FLAG (M16). An O–O, S–S or N–N contact more than 0.05 Å shorter than its window (some superoxides at 1.09 to 1.14 Å) is read as a fault and still reaches G2, and so does a contact between two units. Eir's parameters describe the single ion (O²⁻, S²⁻, N³⁻), not the unit, so the sums of cations bonded to these units are not assessed (R8); and so is the nearest cation to each unit atom, which catches a unit reached only through hydrogen bonds (the H of ammonium in an azide). Atoms Eir takes as cations can be bonded to each other too (S–S in a dithionate, P–P in a hypodiphosphate, B–B in a closo-borate, a metal to the N of a nitrite), and a halogen with no stated charge, which Eir takes as an anion, can be bonded to oxygen. A contact below the packing floor that is 0.75 to 1.10 times the sum of the covalent radii (Cordero *et al.*, *Dalton Trans.* 2008, 2832) is read as such a bond and NOT_ASSESSED (R8), unless the file states the highest valence for the atom that would have to bond: S⁶⁺ beside S⁶⁺ at the length of an S–S bond is FLAG (M16), since either the charge or the position is wrong (#104, #116).
- The half-lattice shift screen counts an anion on a special position once for each symmetry operation that leaves it in place, so the shell spread it reads is understated there and some misplaced cations go unproposed. Counting each anion once is not yet safe: on disordered models it proposes shifts that are not there.
- A cation summed at a valence neither the file nor you stated is FLAG at best (M15), unless a check on distances expunges it or it cannot be assessed. G6 and M17 read the valence, so at an assumed one G6 does not expunge and M17 does not speak: M15's evidence says what they found. G6 still stands for the alkali metals and alkaline earths, which have one valence (#100). State the valence with `--ox` or `config.json`. An assumed anion charge (O as −2, say) is not flagged: Eir's parameters are keyed to the anion's ordinary charge. Until 2.0.51 Eir stopped and asked only when the file had a formula, and otherwise assumed silently and could certify (#67).
- An ion with no bond valence parameters for its anion is reported as NOT_ASSESSED (R1), whether or not the file states its valence. Until 2.0.51, written without charges or with ICSD's `0+`, such a pair was dropped, and a structure left with no bonds was expunged as unreadable (P). Pr⁴⁺–O, U³⁺–O, Np³⁺–O, Ag²⁺–O and Ra²⁺–O are among them: the values Eir carried for these until 2.0.46 are in no release of Brown's table, no other source was recorded, and Chen and Adams (2017) either do not cover them or fit them to fewer than three environments (Ag²⁺–O, two).
- An ion with no measured bond lengths in Gagné's surveys, which cover bonds to O and N, is judged against an estimate and is FLAG at best: interpolated in valence between two measured valences of the same ion, each measured at, or interpolated to, the site's coordination number (Ni³⁺ between Ni²⁺ and Ni⁴⁺), otherwise the sum of Shannon radii. Each estimate carries a band. For a Shannon sum to O or N it is the 95th percentile of how far such sums miss Gagné's means: 5.3% where the radius file holds the cation's radius at the site's coordination number, 23.8% where it is borrowed from another; `tools/measure_bands.py` reproduces both. The rest are chosen: 23.8% for a sum at a fractional valence or to S, Se, Te or a halide, which nothing measured calibrates, and 15.7% for valence interpolation. A site within its band is FLAG (M13), beyond it FLAG (M14). NOT_ASSESSED (R3) is left for an ion with no estimate either, and for a site bonded to more than one kind of anion, whose expected length Eir takes for the first anion listed.

Each will gain a `VALIDATE()` test as it is addressed.

## Citing Eir

If you use Eir, please cite the paper:

> N. Reeves-McLaren, Automated Bond Valence Sum Analysis for Crystallographic Database Quality Assessment: A Systematic Study of Rock Salt Oxides, Halides, and Chalcogenides, *Dalton Trans.*, 2026, **55**, 2868. https://doi.org/10.1039/D5DT03003J

and name the version you used. Each release from 2.0.46 is archived on Zenodo with its own DOI: [10.5281/zenodo.24755882](https://doi.org/10.5281/zenodo.24755882) is 2.0.51, [10.5281/zenodo.24543213](https://doi.org/10.5281/zenodo.24543213) is 2.0.50, [10.5281/zenodo.24516203](https://doi.org/10.5281/zenodo.24516203) is 2.0.49, [10.5281/zenodo.24363040](https://doi.org/10.5281/zenodo.24363040) is 2.0.48, [10.5281/zenodo.24347750](https://doi.org/10.5281/zenodo.24347750) is 2.0.47, [10.5281/zenodo.24138854](https://doi.org/10.5281/zenodo.24138854) is 2.0.46, and [10.5281/zenodo.24138853](https://doi.org/10.5281/zenodo.24138853) always resolves to the latest release. [CITATION.cff](CITATION.cff) has these in machine-readable form, and GitHub's "Cite this repository" button reads it.

Please also cite the sources of the reference data: Gagné and Hawthorne (2015), Brown's compilation and Chen and Adams (2017) for the bond valence parameters, and Gagné's bond length surveys (listed in `Data/gagne_bond_lengths.json`).

## Licence

MIT, © Nik Reeves-McLaren, University of Sheffield. See [LICENSE](LICENSE).

Questions and bug reports are welcome as GitHub issues. [CONTRIBUTING.md](CONTRIBUTING.md) says what to include in a report, and how to change the code or the reference data.
