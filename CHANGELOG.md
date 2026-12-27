# Changelog

Every surviving version of Eir, newest first, with UK dates. Each released version has a tag (`v2.0.45`, `v1.2`, ...). [docs/HISTORY.md](docs/HISTORY.md) explains how the history was recovered and what is missing.

## The eir-bvs package

### Unreleased

**Guests, near misses and bonds nobody has measured (#120).** All 270 entries that EXPUNGE condemned in three random samples of 2,000 COD entries were read one by one. 141 describe something that could not exist and 129 do not, and 28 that could not exist had been let through (139 and 131 until the original papers behind four entries were read). These changes follow from that reading. None accepts an entry that was EXPUNGE.

Now FLAG, where they were EXPUNGE:

- **Guests.** Water, ammonium or a loose cation too close to another guest, or to an anion of the compound, is M16 (`guest_contact`). A guest is found by what holds it: an O or N with no bond but to hydrogen and to ions that hold it by charge alone, and under 0.5 v.u. from those; and, where there are such atoms, the alkali metals, Tl and Ag, and an alkaline earth on a position it does not fill. A guest on one of the compound's own cations is still a clash. An atom of the compound that is out of place can pass for a water, so there are four conditions (`GUEST_BOND_SUM_MAX` and the constants beside it):
  - there is another sign of water: hydrogen in the file, or a second such oxygen that clashes with nothing;
  - no cation of the compound has lost a ligand. For that its bond valence sum must fall short by over 12%, and the bonds, added as vectors, must fail to cancel by over 12% and by less than twice the shortfall (after Harvey, Baggio and Baggio, 2006; `cation_vectors`); or, for a valence of 3 or more, the sum alone by over 30%. Alkali, alkaline earth and rare earth metals, Tl, Ag and part-filled positions are not asked, and where the file gives no charge every usual valence must fail;
  - the atoms in such clashes are 40% of all or fewer;
  - at least 20% of the crystal is not a guest.
- **Two of N, O and F 2.10 to 2.20 Å apart,** as two waters or two oxygens of a large cation can be. `ANION_ANION_HARD` is 2.10 Å. Three things still condemn such a pair (`ANION_ANION_SQUEEZED`): a small cation bonded to both at an angle almost no structure Eir accepts has (`POLYHEDRON_ANGLE_MIN`: under 1 edge in 200), so ICSD 85235 (TbCrO₃, O–O 2.19 Å, GII 0.005) is still EXPUNGE; a cell too small for what is in it, where the median cation has 1.5 times its valence or more (`OVERBONDED_ALL`); and any one cation that fills its position with 1.8 times, as in a pyrochlore whose oxygen coordinate is given for the other setting (`OVERBONDED_ONE`).
- **Positions over-filled by less than 30%**, and a water or loose ion by any amount, are M11, `occupancies_slightly_over`, as pairs of positions have been since #116 (`POSITION_OVERFILL_HARD`).
- **A neighbour that meets only one of two species on a position.** N at 0.5 beside a position of Cu 0.5 and N 0.5 can always be there with the Cu. The packing scan now counts, at each position, only what is too close to the neighbour in question.
- **One atom written 0.02 to 0.05 Å from its own image** is one atom (M12, `off_special_position`), not two that clash.
- **Bonds read as clashes:** O₂⁺ (O–O from 1.05 Å, with nothing else within 2.40 Å); two oxygens up to 2.00 Å apart on one actinide, each with no other so close, a peroxide badly placed; NO⁺ refined at 0.85 to 1.05 Å (M16, `nitrosonium_short`); and the long bonds of an iodate or bromate whose file gives no charges. Some of these are NOT_ASSESSED for another reason, not FLAG. An oxygen may have two others at the length of a bond, not six.

Now EXPUNGE, where they were not:

- **A bond to oxygen more than 15% shorter than any measured for the element,** at any valence and coordination (G6, `contact_below_any_measured`). It is not asked of Am, Cm or Tc, whose data rest on fewer than ten polyhedra, of nitrogen, or of a species on less than half its position. G6 needed 50 measured polyhedra of the same ion at the same coordination, so a wrong coordinate that gave the site an unusual coordination hid itself: Ga–O of 1.47 Å in COD 1010583, whose coordinates are given for another origin than the one the file states.
- **One label with an occupancy of 1.30 or more** (#118). MgO with two oxygens on each site was ACCEPT. A single label from 1.02 to 1.30 is FLAG (M11).

Also:

- **G4 no longer blames a sound site** for a shift that clears some screens and makes the GII worse (`shift_verdict`). COD 7218127 is still EXPUNGE, on G2, for the O–O of 1.83 Å that is its fault.
- **A space group with two origins, and a file that states neither** (#119): where the origin Eir reads puts atoms too close and the other does not, the entry is NOT_ASSESSED (R7). So is a file that gives the other origin by `_space_group_IT_coordinate_system_code`, which Eir does not read.
- **Five bond valence parameters are gone.** Ta⁴⁺–O, Ti²⁺–F, Ru³⁺–F, Pb⁴⁺–Br and Po⁴⁺–F rested on Brown's private communications, marked "unchecked" in bvparm2020, and imply bonds 0.26 to 0.45 Å longer than the ionic radii allow; rutile TaO₂ summed to about 12 v.u. The pairs are NOT_ASSESSED (R1). A new test holds every other parameter to 0.20 Å. The table has 1,507 entries.

In the three samples together (5,874 entries read by Eir) 187 are now EXPUNGE, where 270 were. On Claude's reading 149 of the 187 are right (80%), where 141 of the 270 were (52%). Six of the 38 wrong ones have a polyhedron pinched much as in TbCrO₃; Claude had read five as inaccurate and not impossible, and one as under pressure. One right expulsion is lost, 1008067, now FLAG, and nine are gained, with one wrong one (9004597, a Na position given 1.5 atoms); 20 of the 169 entries known to be impossible are still not EXPUNGE, and three of those are accepted. Six entries go from ACCEPT to FLAG, all for a label with an occupancy a little over one. The limits were chosen with these same entries in view, so the 80% is not a prediction: that needs a fresh sample. No crystallographer has checked the readings.

Controls. Of 600 COD entries each given one wrong or two swapped digits in a coordinate, 329 are EXPUNGE (319 before) and 39 are accepted (40). Of 600 cells shrunk by 5 to 20% per edge, 223 are EXPUNGE (216 before) and 61 accepted (62). Of 1,277 ICSD structures 203 are EXPUNGE (230 before); 31 no longer are, none of them accepted, and four newly are. Most of these were picked for their short contacts, and the changes have not been read one by one.

**EXPUNGE now means physically implausible (#116).** It said the atoms cannot be where the file puts them, and was also given for doubt about a valence, a bond Eir does not model, a missing neighbour or a slightly over-full pair of positions. Those are now FLAG. Nothing that was EXPUNGE is accepted.

- **How often both atoms are there.** G1, G2, G5 and G6 condemn a contact only where the two positions' occupancies total 1.30 or more, so that the model puts both atoms there in at least 30% of cells (`TOGETHER_MIN`). Below that the entry is FLAG (M11). Positions within 0.80 Å of each other are one split atom and are totalled together (`ONE_ATOM_REACH`). Two or more labels that fill one position more than 5% beyond one atom are still EXPUNGE (30% since #120).
- **Anions.** Two of N, O and F are condemned below 2.20 Å (2.10 Å since #120) and flagged from there to 2.35 Å (`ANION_ANION_HARD`). A pair at the length of a bond between them (a peroxide, a disulfide, a nitrate or sulfate whose N or S was read as a nitride or sulfide) is FLAG (M16, `anions_at_bond_length`), and so are two anions bonded to the same one.
- **Cations.** Two cations that could be bonded, neither being an alkali or alkaline earth metal, are condemned below 0.85 of the sum of their covalent radii where that is under 2.20 Å (`COVALENT_PAIR_RATIO`). Mo, Tc, W, Re and Os below their highest valence, which make multiple bonds, go down to 0.65.
- **Bonds.** G6 condemns a bond more than 15% shorter than any measured for the element at that coordination. From 10% shorter than any measured for the ion it is FLAG (M8, `contact_short_of_measured`). A bond to hydrogen is judged by the covalent radii, not by 1.20 Å.
- **Missing neighbours.** G7 no longer condemns. What it found is now M17, `coordination_incomplete`, FLAG.

Two rules go the other way, because physically implausible structures were only flagged. G1 also condemns a contact shorter than 0.60 of the sum of the two covalent radii (`CATION_ANION_RATIO`; a Ta–O of 1.31 Å). G6 also condemns a full site whose bonds are on average more than 15% shorter than the mean measured for that element at that coordination, whatever its valence (`IMPLAUSIBLE_MEAN_RATIO`; MgO in half its volume).

All these limits are chosen, from two random samples of 2,000 COD entries and the distances quoted beside them in the code. In those samples 182 entries are now EXPUNGE, where 292 were; on Claude's reading 13 of the 182 are wrong, where 76 of 291 were. In a third sample of 2,000, drawn after the limits were set, 88 are EXPUNGE where 146 were, and 18 of the 88 (20%) are wrong where 56 of the 146 (38%) were. Half of the 18 are part-filled positions, most of them disordered water. No crystallographer has checked these readings. New columns: `min_bond_together` and `min_bond_together_to`.

**The mean bond length counts every bond (#114).** `avg_bond_length` was the mean of the distinct distances in a site's shell, whatever number of bonds each had. The Y of Y₂Ti₂O₇, with two bonds at 2.186 Å and six at 2.486 Å, read 2.336 Å where its mean is 2.411 Å. M10 and M14 compare that mean with Gagné's, which are over every bond. `shannon_diff` had the same fault. Both now weight each distance by its bonds. Sites whose bonds are all equal do not change, and nor do the bond valence sums, GII or the shortest bond.

On 4,806 ICSD structures (1,254 pyrochlores, 938 perovskites, 1,881 spinels and 733 fluorites) the mean moves by 0.01 Å or more in 1,633, and three verdicts move, all spinels: ICSD 217851 (FLAG, M10 to M1), 83016 (FLAG M10 to ACCEPT_HETEROVALENT M3) and 84377 (ACCEPT_IMPRECISE M9 to FLAG M10). M10's limit of 2 standard deviations was fitted with the old mean. Measured again with the new one, the step is still at 2, so it stands. The legacy type-8 flag, which reads `shannon_diff` and decides no verdict, changes in 47 files.

**A lone pair is no longer read as a misplaced cation (#110).** G4 expunges a cation whose split shell is mended by moving it half a lattice vector, and a cation with a lone pair has a split shell where it stands. Moving the Te of Ag₂TeO₃ clears both failing screens and takes the GII from 0.047 to 1.522. A shift is now not supported where it leaves the GII more than three times what it was and above 0.5 v.u. (`SHIFT_GII_RATIO_MAX`, `SHIFT_GII_MAX`, both chosen; the one shift known to be right that raises the GII, in a CaTiO₃ entry, doubles it, to 0.42).

- A shift that could not be tested is FLAG (M7, `split_shell_not_tested`), where it was EXPUNGE.
- The test found no site to move in files that list their anisotropic displacements before their coordinates, as many mineral files do. It now reads the loop that holds the coordinates.
- A run in which no shift could be tested stopped with `KeyError: False`, and gave no verdict on any file in the folder. It no longer does.

G4 expunged seven of 1,967 random COD entries, for cations of S, Se, Te, Br or I, and on Claude's reading all seven are sound. Six are now FLAG, and one is still EXPUNGE on another gate.

**An atom the file never placed is no longer read at a position (#108).** Some files name an atom whose position was not found, with `_atom_site_calc_flag` set to `dum` and coordinates of -1, -1, -1. Eir took them literally, so the entry contradicted its multiplicities (P2) or put several atoms at the origin (G5). The reading stage now leaves out such a hydrogen and says so in `cif_reading_notes`. Any other atom without a position leaves the structure incomplete, and the file is NOT_ASSESSED (R1, `atoms_not_placed`). Of 3,736 COD entries to hand, 15 hold such atoms.

**The packing gates judge close pairs by more than one distance (#106).** G2 condemned any two anions under 2.35 Å and G5 any two cations under 2.40 Å, and sound structures come closer than both: the edges of an AsF₆⁻ ion or of edge-sharing AlO₅ and NbO₆ polyhedra, the boron atoms of ordinary borates, bonds between metals.

- **Cations.** G5 condemns below 2.20 Å (`CATION_CATION_HARD`), or 2.05 Å between two of Li, Be and B. From there to 2.40 Å the entry is FLAG under a new code, M16, `cations_close`, where the pair is long enough for a bond between those two elements or one position is partly empty; two bariums 2.3 Å apart are still a clash. Two B or Be atoms bonded to one and the same anion are clear from 2.25 Å. Two monovalent cations keep their single limit of 2.00 Å.
- **Anions.** An O–O, F–F or O–F pair under 2.35 Å that a small cation holds is FLAG (M16, `anions_close`) where its angle at that cation is one that sound structures reach (`POLYHEDRON_ANGLE_MIN`, measured by coordination number on 1,056 structures Eir accepts or notes only a caveat on), and EXPUNGE otherwise. An angle never clears such a pair: a rutile with its oxygen misplaced by 0.16 Å has an ordinary one. The F–F of a bifluoride ion is set aside.
- **Disorder.** An anion pair at 2.20 to 2.35 Å where one position is at least a tenth empty is FLAG (M11, `anions_close_part_filled`): a refined position is an average.

New columns: `near_contact` and `near_contact_ions`. Of the 291 random COD entries that were EXPUNGE before #100, 53 more now are not. On Claude's reading of each, 46 had been expunged wrongly, five could not be decided, and two were sound expulsions that are now flags (1511242, 6000107). Eight are accepted, all of them borates whose boron atoms share an oxygen.

**A covalent bond between two ions of like sign is no longer read as a clash (#104).** The packing floors are for ions that repel, and G5 and G2 also applied them to atoms bonded to each other: the S–S of a dithionate, the P–P of a hypodiphosphate, the B–B of a borane, a metal and the N of an oxynitride whose file gives no charges, and the Cl–O bonds of a perchlorate whose Cl Eir took as chloride. A contact below its floor at 0.75 to 1.10 times the sum of the covalent radii (Cordero *et al.*, 2008, as gemmi carries them) is now a bond (up to 1.05 times for a halogen beside O or F), and the structure NOT_ASSESSED (R8, `covalent_contact`), unless the file states the highest valence for the atom that would bond, or a full octet for both (two S²⁻). Metal–metal contacts are judged as before. This takes up the first item of #45. Of the 291 random COD entries that were EXPUNGE before #100, 35 more now are not, all of them NOT_ASSESSED: on Claude's reading of each, 34 had been expunged wrongly and one could not be decided.

**Ordinary disorder is no longer read as a clash (#102).** Three rules, each leaving the entry FLAG at best:

- G6 judged a site's shortest contact even where it joined two partly filled positions the model never fills together (a zeolite's K at 0.35 with a water at 0.60, 1.38 Å away). It now judges the shortest contact that must sometimes be there (`min_bond_coexisting`), and a site with only the other kind is M11, `bond_between_alternatives`. G1, G2 and G5 have asked this since 2.0.46.
- G6 also judged minority species, which M8, M10 and G7 do not. These are now M8, `minority_contact_short`.
- An over-fill of less than 5%, of one position or of a close pair, is M11, `occupancies_slightly_over`, with the detail in a new `occupancy_slip` column (`OVERFILL_SLIP_MAX`, chosen). Above that the gates stand. This takes up the third proposal in #94.

A hydrogen written at a heavier atom's position, as some files write a water or a hydrogen that was not found, no longer condemns it, and is M11 too; nor does it count when the packing gates ask whether two part-filled waters can be filled one at a time. Of the 291 random COD entries that were EXPUNGE before #100, 26 more now are not, and none is accepted: on Claude's reading of each, 23 had been expunged wrongly, two could not be decided, and one was a sound expulsion that is now a flag (1526342).

**An assumed valence no longer condemns (#100).** Where a file states no valence for an element, Eir assumes one (M15), and G6 (a bond shorter than any measured for the ion) and G7 (a shell too small, with a sum to match) were then judged on the assumption: the N of an ammonium salt or a nitride, taken as N³⁺, was EXPUNGE for bonds N³⁺ does not have. Neither now expunges at an assumed valence. The site goes on to the other gates, and M15's evidence says what G6 or G7 found. G6 still stands for the alkali metals and alkaline earths, which take one valence, so a file that omits it leaves nothing in doubt. On 1,967 random carbon-free COD entries, 35 of 291 EXPUNGE become FLAG (32) or NOT_ASSESSED (3), and none is accepted. Claude read each of them, and no crystallographer has checked that reading: 32 of the 35 had been expunged wrongly, one could not be decided, and two were sound expulsions that are now flags (1527235, 1559080). Files that state their valences are judged as before.

**A multiplicity column that holds site-symmetry orders is read as such (#98).** SHELXL and OLEX2 wrote each site's site-symmetry order in `_atom_site_symmetry_multiplicity`, which is the number of operations in the cell divided by the multiplicity; the IUCr has since superseded the name because programs disagreed about it (checkCIF's PLAT700). Eir took the number as the multiplicity, so the file seemed to contradict its own coordinates and was EXPUNGE (P2). The reading stage now converts the column where order × images equals the number of operations at every site and the column cannot be multiplicities, and says so in `cif_reading_notes`. It reads the column, never the program's name. One site in disagreement and nothing is changed, so P2 still catches a file that contradicts itself. In some groups a single faulty site could pass that test by accident, so it asks for two distinct positions that tell the two readings apart (`ORDER_POSITIONS_MIN`, chosen), or one with the file's formula in agreement to 2% (`ORDER_FORMULA_TOL`, chosen). The Bond_Str weights and the formula charge that finds homopolar units read the same column and are corrected with it. Of 3,906 COD entries to hand, 581 have the column and 90 were P2: 84 of those hold orders and are no longer P2, and six are left. None of 10,944 ICSD entries is converted.

**A file the reading stage copies keeps its uncertainties (#98).** The neighbour and uncertainty passes looked in the user's folder and the row loop looked for the copy, so a structure read from a copy had no `bvs_sigma` or `gii_sigma` and could not be asked M9. Both now use the copy. On 79 COD entries rerun, four move from ACCEPT to ACCEPT_IMPRECISE (M9); no bond valence sum or index changes.

**gemmi 0.7.5 or later is required (#96).** Where a CIF gives its space group only by number, Eir sets it on gemmi's structure, and gemmi 0.6.x has no setter for that: with 0.6.7 the package would not import. `pyproject.toml` and `requirements.txt` asked for 0.6.5 or later; both now ask for 0.7.5, the oldest version tested. No results change.

**Close anion pairs are reported (#94).** A new `anion_close_pairs` column says how many anion pairs lie under the packing floor, how many the alternatives rule sets aside as complementary, and, for pairs it cannot, the shortest one with the forced co-occupation (occupancy sum minus one). G2's evidence string carries the same text. Reporting only: no verdict, tier or threshold changes.

### eir-bvs 2.2.0 – 2 December 2026

**The 2.0.51 engine, which no longer stops to ask for valences.** `eir.check()`, `eir.check_folder()`, `eir check` and `eir batch` assume a valence the file does not state and flag it (M15), where they raised `OxidationStatesNeeded` (exit status 3 at the command line); the exception is kept only so that code catching it still runs. That changes what the package does, hence 2.2.0 rather than 2.1.5. The plain-English explanations cover `valence_assumed` (M15) and `no_valence_to_assume` (R1). The data change with #77, #78, #79 and #85. Nothing else in the package changed.

### eir-bvs 2.1.4 – 25 November 2026

**The 2.0.50 engine.** The one-page report lists the seventh geometry screen (#60), and the plain-English explanations cover the new reasons: `bond_lengths_estimated` (M13), `polyhedron_size_off_estimate` (M14) and `mixed_ligand_shell_not_estimated` (R3), with G7's floor now tabulated or measured. Two checks join the repository's tools, not the package: `tools/audit_radii.py`, which checks the radii file against Shannon's table, and `tools/measure_bands.py`, which re-measures the estimate bands. Nothing else in the package changed.

### eir-bvs 2.1.3 – 24 November 2026

**The 2.0.49 engine.** The one-page report explains the two new reasons (`position_overfilled` and `dopant_beside_mobile_ions`), lists the position-occupancy screen with the others, and highlights no bond for an over-filled position. Nothing else in the package changed.

### eir-bvs 2.1.2 – 19 November 2026

**The 2.0.48 engine.** The one-page report explains R8. Nothing else in the package changed.

### eir-bvs 2.1.1 – 18 November 2026

**The 2.0.47 engine.** The one-page report explains the five new codes (R5, R6, R7, P2, M12). Nothing else in the package changed.

### eir-bvs 2.1.0 – 11 November 2026

**A command line, a Python interface and a one-page report, on the 2.0.46 engine**

- `pip install` from GitHub; `eir check`, `eir batch` and `eir validate`
  from the command line, and `eir.check()`, `eir.check_folder()` and
  `eir.validate()` from Python.
- One structure in, one page out: the verdict in plain English, the
  evidence and code that decided it, the number to quote, the four facets,
  the six geometry screens, every site against Gagné's measured bond
  lengths, and a drawing of each coordination polyhedron.
- Oxidation states from `--ox Na=1,Mn=4,O=-2` for Rietveld output, which
  rarely carries them.
- The engine is the notebook's own cells, copied by
  `tools/build_engine.py`; CI fails if the two drift apart. No verdict, sum
  or index changes. On 200 ICSD entries every output file matched the
  notebook's, serially and in parallel (docs/PACKAGE.md).
- Tested on Python 3.11 to 3.13 with pandas 2 and 3 on Linux, and on
  Python 3.13 with pandas 3 on Windows and macOS.

## Eir 2.0 series

### 2.0.51 – 2 December 2026

**A valence nobody stated is assumed and flagged; Gagné's nitride parameters; every cation Shannon lists has a radius; six measured means corrected from the papers' raw data; one misfiled row of Brown's read correctly**

Against 2.0.50, on 1,742 ICSD entries (the 1,442 of 11,444, one per ICSD code, that any of these changes could touch, and 300 others drawn at random as controls), 179 change verdict: 168 through the assumed valences (#67: 141 to FLAG on M15, 26 to NOT_ASSESSED on R1, one EXPUNGE from G1 to G7) and 11 through the new radii (#78: eight Fe⁴⁺ ferrates from R2 to FLAG on M13, two with fractional Fe to M4, one from R2 to R3). None of the controls moves. The entries below give each change's own share.

- **Gagné's (2021) nitride parameters, where they rest on enough polyhedra** (#77). Eir reads Gagné's (2021) survey of inorganic nitrides for its N³⁻ bond lengths but took its N³⁻ bond valence parameters from Brown's compilation, which predates it: of 87 usable entries, 35 were Brese and O'Keeffe's (1991) extrapolations with b fixed at 0.37 and 13 Brown's private communications. Against Gagné's measured nitride means, at each ion's commonest coordination with at least five polyhedra (30 ions), a regular polyhedron with those parameters missed by a median 1.2%, and the large monovalent cations were badly underbonded: Rb⁺N₈ at its measured mean summed to 0.72 v.u. and Cs⁺ at CN 8, 10 and 12 to 0.59 to 0.77. Gagné (2021, *Chem. Sci.* **12**, 4599, Table 1) fitted R₀ and b for 76 cations to that survey, but many on one to three polyhedra, some mixed O/N; with all 76, rock-salt GdN sums to 1.93 v.u. (2.85 before) and TbN, DyN and SmN to 2.14 to 2.19. So, by the rule NRM set (2 Dec 2026; both thresholds chosen), his fit replaces any entry where it rests on at least 10 nitride polyhedra and fills a pair nothing else gives where it rests on at least 3: 32 entries, 28 of them replacing Brown's rows or Chen and Adams's Nb⁵⁺–N (kept, with their values and the reason, in `bvs_parameters_excluded.json`), and four new, for N⁵⁺, Ce³⁺, Eu³⁺ and W⁶⁺, whose nitrides were NOT_ASSESSED (R1). Each records how Gagné fitted it (`gagne2021_fit`) and on how many polyhedra (`n_polyhedra`). V²⁺, V⁵⁺, Cr⁵⁺, Cr⁶⁺, Mn⁵⁺, Co⁺ and Au⁺, which he alone gives and on fewer than three, still have none. At each ion's commonest coordination, a regular polyhedron at its measured mean moves most for Cu²⁺ (+29% of its valence), Rb⁺ (+25%), Sr²⁺ and Cs⁺ (+20%) and K⁺ (−13%). `tools/audit_bv_table.py --gagne2021 TABLE1.csv` checks the entries and the rule against a copy of Table 1. On 1,742 ICSD entries, every one of 11,444 that #77, #78, #79 or #67 can touch (the 546 with N³⁻ among them) and 300 drawn at random from the rest, no verdict moves against 2.0.50; six keep their verdict with a slightly different index or uncertainty.
- **Every cation Shannon lists has a radius** (#78). #69 made every entry in `Data/shannon_radii.json` Shannon's (1976) radius at its CN, a straight line between his, or derived from Gagné, but did not add the ions he lists that the file never held. Compared with four independent electronic copies of his table, 15 were missing: Am²⁺, At⁷⁺, Br³⁺, F⁷⁺, Fe⁴⁺, Fr⁺, No²⁺, Np²⁺, Pd⁺, Pd³⁺, Po⁴⁺, Po⁶⁺, Pt⁵⁺, Ru⁸⁺ and Xe⁸⁺ (D⁺ is left out; Eir reads deuterium as H). They take his ionic radius at each CN he lists, 19 entries, recorded in `shannon_radii_sources.json`. A synthetic SrFeO₃ with its valences stated was NOT_ASSESSED (R2, no ionic radius for Fe⁴⁺) and is now judged against an estimate (FLAG, M13): Gagné surveyed Fe²⁺ and Fe³⁺ bonded to O but not Fe⁴⁺. `tools/audit_radii.py` fails if a cation Shannon lists is missing. The estimate bands are unchanged (5.3% on 422 configurations, 23.8% on 163): Gagné measured none of the 15. On the same 1,742 ICSD entries, against #77, eleven verdicts move and nothing else: eight Fe⁴⁺ ferrates (ICSD 28363, 92330, 92347, 92348, 215968, 220056, 248483 and 249000) from NOT_ASSESSED (R2) to FLAG (M13), each within its estimate band; two with fractional Fe (3.50 and 3.59) from NOT_ASSESSED (R3) to FLAG (M4, mixed valence), now that Fe⁴⁺, the nearest whole valence, has a radius to estimate from; and ICSD 412418, whose Br³⁺ now has a radius, from R2 to R3 on an N⁵⁺ bonded to both F and O. None of the 300 controls moves.
- **Fourteen measured means checked against their papers** (#79). Hawthorne and Gagné (2024, *Acta Cryst.* B**80**, 326, Table 2) list grand mean bond lengths for the same 459 O²⁻ configurations as `Data/gagne_bond_lengths.json`, and 14 differed by more than rounding. Each source paper prints two tables that should agree exactly, per-bond means and grand means of polyhedra, and publishes its raw bond lengths polyhedron by polyhedron; the spreadsheet Eir's file comes from follows the per-bond tables, the 2024 table mostly the grand-mean tables. Recomputed from the raw files, six of Eir's means were wrong: P³⁺ at CN 3 (1.536 to 1.656 Å; the per-bond table gives a value close to the P⁵⁺ mean, which the paper's own grand-mean table and raw data contradict), Sn²⁺ 5 (2.469 to 2.451), Th⁴⁺ 8 (2.418 to 2.425), Rb⁺ 10 (3.146 to 3.142), Cu³⁺ 4 (1.850 to 1.846) and Np⁷⁺ 6 (2.051 to 2.048). For Sn²⁺, Th⁴⁺, Rb⁺ and Cu³⁺ the spreadsheet counts one outlying polyhedron more than the raw file holds. The other eight are right and the 2024 values wrong: for Mg²⁺ at CN 5, 2024's 1.966 Å comes from a grand-mean row whose smallest polyhedral mean is shorter than any single bond, and Tl⁺ at CN 8 from a row whose statistics repeat CN 7's. Each of the 14 entries records both tables' values, the raw mean, the 2024 value, the reason and, where it changed, the spreadsheet's record (`check`); `_metadata.checked_against_papers` gives the rule and the other differences the raw files show (before the change, 433 of the 459 matched them; in 12 the raw file holds fewer polyhedra than both tables, which are kept). Sn²⁺'s radius at CN 5, derived from its mean (#69), follows: 1.089 to 1.071 Å. The estimate bands are unchanged. On the same 1,742 ICSD entries (the 398 with P³⁺, Rb⁺, Sn²⁺, Cu³⁺, Th⁴⁺ or Np⁷⁺ among them), against #78, no verdict moves; one Rb⁺ entry already EXPUNGE on G6 now quotes its measured minimum over 107 polyhedra instead of 108.
- **A valence nobody stated can flag but never certify, and a pair with no parameters is R1 however the file is written** (#67). Where a CIF stated no usable valence for an element (no charges, or ICSD's `0+`), Eir stopped and asked (`OxidationStatesNeeded`) only if the file had a formula; otherwise it took the element's first usual valence from `Data/common_oxidation_states.json` and judged the structure as if the file had stated it, so MnO written without charges was ACCEPT and GeI₂ was summed as Ge⁴⁺. Now nothing stops to ask, in the notebook or the package: an unstated valence is assumed, now with the sign the element's role at the site needs (the lists run lowest first, so the S of a sulfate written without charges had been taken as −2), and every cation site summed at one is FLAG at best, with a new code, M15 (`valence_assumed`), naming the valence and, where the file gives a formula, what the formula sums to at the valences assumed (GeI₂: +2; `examples/SrTiO3_refined.cif`, where Ti is taken as +3: −1). `--ox` or `config.json` still gives a full verdict, and `OxidationStatesNeeded` is kept only so that code catching it still runs. M15 is asked straight after M5, ahead of the other M codes, almost all of which read the valence, and ranks with the caveats, above M13. An element with no usual valence listed (Np, Pu, Am, Ra, Po and others) is now NOT_ASSESSED (R1, `no_valence_to_assume`) rather than summed at 0, and a noble gas with no stated valence stays out as a guest, as before. Separately, a cation–anion pair with no parameters at any of the element's usual valences was dropped when the valence was unstated, so RaO written without charges, or as Ra0+ O0+, was EXPUNGE (P, 'No M-X bonds found') where RaO written Ra2+ O2- was NOT_ASSESSED (R1); it is now R1 however it is written. The README and CELL 2 state the rule (`ASSUMED_VALENCE_SOURCES`). One `VALIDATE()` gate test and the package tests in `tests/test_valences.py` pin it. On the same 1,742 ICSD entries, against #79, 168 verdicts move, every one in a file that states no usable valence for at least one element; none of the 300 controls moves. 141 become FLAG (M15): 113 from FLAG (M13), 18 from ACCEPT, six from M1, two from M8, and one each from ACCEPT_HOMOVALENT and ACCEPT_IMPRECISE. 26 become NOT_ASSESSED (R1): 21 that were EXPUNGE (P), tellurides, selenides and phosphides of Pb²⁺, Eu²⁺, Ce³⁺, Nd³⁺, U⁴⁺ and Rh³⁺, whose pairs have no parameters and whose counterparts written with charges were already R1, and ICSD 196752, whose Np has no usual valence; four that were FLAG (M13) on another cation while a Pb²⁺–Te or Mo–I pair was dropped unseen; and ICSD 23120 (CsIBr₂), R3 before and R1 now, its I taken as +5 at the centre of IBr₂⁻. ICSD 170237, a ruthenium nitrosyl whose nitrosyl N is written N0+, stays EXPUNGE, on G7 instead of G1, now that N is taken as +3, as in NO⁺. Four keep their verdict with different evidence: three R1 nitronium salts (ICSD 112398 to 112400) now name their O site first, and ICSD 291931 keeps P with a different message.
- **Pm³⁺–I, which Brown's file lists as a second Pm³⁺–Cl row** (#85). Brown's bvparm2020 gives Zachariasen's (1978) lanthanide halide rows in the order F, Cl, Br, I; for Pm³⁺ the fourth is labelled Cl. It sits where I belongs, and its R₀, 2.82 Å, lies between Zachariasen's Nd³⁺–I (2.84) and Sm³⁺–I (2.80), so it is read as Pm³⁺–I (inferred from the file; his paper has not been checked). Pm³⁺–Cl keeps 2.45 Å; Pm³⁺–I, which had no parameter (R1), takes 2.82 Å, b 0.40, recording the correction (`brown_row_corrected`), and `tools/audit_bv_table.py` reads the row the same way (`BROWN_CORRECTIONS`). The table now holds 1,512 entries. `tests/test_parameters.py` pins it, with a ReO₃-type PmI₃ that sums to 3. None of the 11,444 entries in the regression set contains Pm, so no verdict moves.

### 2.0.50 – 25 November 2026

**An ion with no measured bond lengths is judged against an estimate and flagged; every radius is Shannon's, a straight line between his, or measured; Brese and O'Keeffe's parameters serve elements with one valence**

Against 2.0.49, 1,858 of the 8,046 structure rows of the regression sets change verdict (1,035 distinct ICSD entries; many sit in more than one set): 1,853 from NOT_ASSESSED to FLAG (1,518 to M13, four of them from R1 and the rest from R3; 17 to M14; and 318 to codes R3 had been asked ahead of: M6 147, M8 93, M4 62, M1 11, M5 4, M11 1), 3 from R3 to R2 (I⁺ with no radius), 1 from R3 to R8 and 1 from EXPUNGE on G7 to EXPUNGE on G2. The entries below give each change's own share.

- **G7's floor no longer falls when the radius file reaches lower** (#72). G7 expunges a dominant cation summing to less than half its valence at a CN below the smallest the radius file holds. #69 added Shannon's Zr⁴⁺ at CN 4, and two (Zr₀.₉Sc₀.₁) positions at CN 4 summing to 0.82 for Zr⁴⁺ (−79%, GII 3.09; ICSD 126284 and 126285) went from EXPUNGE (G7) to ACCEPT_HOMOVALENT: the old file's floor of CN 6 had caught them. The floor is now the larger of the file's smallest CN and the smallest CN Gagné measured for the ion bonded to the site's ligand (Zr⁴⁺–O from CN 6), and the evidence says which ("below the smallest measured (6)"). Firing at any CN instead would have expunged 68 more structure rows in the regression sets (59 entries), among them 16 Cs iodides whose Cs⁺, mostly at CN 12, sums to 0.37 to 0.46. With the larger floor, against #69, the two return to EXPUNGE (G7) and nothing else changes; on output written before #69 it changes nothing. It still takes the radius file's floor alone for S, Se, Te and halide ligands, mixed shells and ions Gagné did not survey. The coordination screen (`cn_plausible`) and triage's "bonds missing" list still use the radius file's range, so a report can show that screen passing beside a G7 verdict on a measured floor. `VALIDATE_GATES()` test 19.
- **Every cation radius is Shannon's, a straight line between his, or measured** (#69). `Data/shannon_radii.json` held 75 cation entries that were not Shannon's (1976) ionic radius at their CN, with no record of where they came from. Tested against Gagné's measured mean bond lengths to O and N: of the 38 configurations where Shannon gives a radius at the CN, his sum was closer by more than half a percentage point in 21 and the file's in 6 (five of those on 12 or fewer polyhedra), and they were within half a point in 11. The file's worst were Shannon's CN 6 radii put at CN 3 for the nitrate and carbonate ions (N⁵⁺ 0.13 Å for −0.104, C⁴⁺ 0.16 for −0.08), 19% and 18% long on 468 and 389 polyhedra, I⁵⁺ at CN 6 (0.62 for 0.95, 12% short) and Ag⁺ at CN 4 and 5 (0.81 and 0.90 for 1.00 and 1.09, 8 to 9% short). By the rule agreed on #69: Shannon's ionic radius where he lists the ion at that CN (36 entries changed; where he gives several, the plain coordination over square-planar or pyramidal and high spin over low, while entries that already held one of his values keep it, so Co³⁺ and Ni³⁺ at CN 6 keep his low-spin radii); every CN he lists for an ion the file holds is now in it (63 added: Se⁶⁺ at CN 4, for one, on 187 polyhedra, borrowed the CN 6 radius, 0.42 Å, 10% off Gagné's mean, and now takes his 0.28, 1.5% off); a straight line in CN between his nearest CNs either side where he lists the ion but not that CN (9: Li⁺ at 5, Na⁺ at 10, Ce⁴⁺ at 7 and 9, Hg⁺ at 4, N⁵⁺ at 4, Nb⁴⁺ at 7, Nb⁵⁺ at 5, Th⁴⁺ at 7); otherwise removed (21 entries outside his range, so Eir borrows his nearest CN). Of the ions Shannon does not list, Br⁺, Cl⁺, I⁺, Ir⁶⁺, Ru⁶⁺ and S²⁺ are removed, so their sites are NOT_ASSESSED (R2, no ionic radius); Sn²⁺ is derived from Gagné's measurements, his mean Sn²⁺–O bond length at each CN he measured (3 to 9; CN 7 and 9 rest on 2 and 1 polyhedra) less the O²⁻ radius Eir looks up there, where it would otherwise have been R2 too (litharge SnO was ACCEPT, and would have been R2). `Data/shannon_radii_sources.json` records every change, addition, removal, interpolation and derivation, with the old value and the reason. `tools/audit_radii.py` now fails on any cation entry that is neither Shannon's nor a valid recorded interpolation or derivation, or on any CN of his missing for an ion the file holds, and a test runs it against a copy of Shannon's table as pymatgen distributes it (`tests/data/shannon_1976.json`). Besides #11's estimates, the radii set each site's plausible coordination range, which the coordination screen and G7 read: it now starts higher for As³⁺ (CN 6), Pd⁴⁺ (6), Nd²⁺ (8), Sm²⁺ (7) and Hg⁺ (3), and lower for 14 ions, among them K⁺, Pb²⁺, Zr⁴⁺, Se⁶⁺ and Te⁶⁺ (CN 4), U⁶⁺ (2), H⁺ (1), Te⁴⁺ (3) and Sn²⁺ (3), so a tetrahedral selenate, for one, is no longer below its range. The radii also feed the radii-ratio screen, the per-site Shannon comparison (`shannon_diff`, `shannon_source`, `flag_type8`) and the coordination-quality and shadowing checks. With the settled radii `tools/measure_bands.py` re-measures #68's bands: 5.3% on 422 configurations where the radius is held at the CN and 23.8% on 163 where it is borrowed (585 in all: Sn²⁺'s 8 are left out, since its radii come from them). Against #68, on the regression sets: 8 structures (16 rows, as each sits in two sets) move from M13 to M14, rock salt VO whose V²⁺–O bonds of 2.03 to 2.06 Å sit 5.9 to 7.2% under their Shannon sum, beyond the new 5.3%; 3 move from FLAG (M8) to NOT_ASSESSED (R2), Cs and Rb compounds whose I⁺, bonded to Cl, now has no radius (ICSD 14260, 215597, 269975); ICSD 36202 stays EXPUNGE, on G2 where it was G7, now that K⁺ at CN 4 is Shannon's; and 2 move from EXPUNGE (G7) to ACCEPT_HOMOVALENT (M2): ICSD 126284 and 126285, whose (Zr₀.₉Sc₀.₁) position at CN 4 sums to 0.82 for Zr⁴⁺ (−79%, GII 3.09). G7 asks for a CN below the smallest Shannon lists, and he lists Zr⁴⁺ at CN 4; the old file's floor of CN 6 had caught them. 44 more change evidence only, all estimates following the corrected radii: Ag⁺–I at CN 4, for one, is now judged against 3.200 Å (3.010 before) and Hg⁺ at CN 7 against 2.590 Å (2.420).
- **Each estimate is judged on its own band** (#68). #11's single band, 15.7%, mixed two populations of Shannon sums: on the configurations Gagné measured, bonded to O or N, the sum misses by 7.7% at the 95th percentile where the radius file holds the cation's radius at the site's CN (389 configurations, median 1.9%) and by 23.1% where Eir borrows it from the nearest CN the file holds (204, median 3.8%). One band was twice too loose for the first and too tight for the second: the file holds N³⁺ at CN 6 only, as Shannon does, so a CN 2 nitrite at 1.24 Å, 18% under its sum of 1.51 Å, was called off its estimate. Each estimate now carries its band in `bl_estimate_band`, and M14 reads it: `ESTIMATE_BAND_AT_CN`, 7.7% as #68 measured it (5.3% once #69 settles the radii), for a Shannon sum to O or N at an integer valence whose cation radius the file holds at the CN, and `ESTIMATE_BAND_BORROWED`, 23.1% (23.8% after #69), for any other Shannon sum. That takes in two chosen cases: a sum to S, Se, Te or a halide, which nothing measured calibrates, and a sum at a fractional valence, which is made at the nearest integer valence (V at 2.5 as V²⁺) and so is never tested by the 7.7% population. `ESTIMATE_BAND_VALENCE` = 15.7% for valence interpolation is chosen too, kept from #11: its own 4.4% rests on 19 integer valences, and a fractional valence interpolates across a change of chemistry (Te written at 5.26 to 5.32, between Te⁴⁺ and Te⁶⁺, in ICSD 261939, 261942 and 261943). Output written before #68 is judged on #11's 15.7% (`ESTIMATE_BAND_LEGACY`). "Holds" means `Data/shannon_radii.json`, not Shannon's own table: 54 of the 593 configurations fall the other way by his table, which would give 7.0% on 415 and 24.1% on 178, because some cation entries are not his; #69 settles those entries and re-measures the bands. Shannon sums come from one function, `shannon_bond_estimate`, which `tools/measure_bands.py` calls to reproduce the two measured bands from the Data folder; a test fails if they drift, so they are re-measured whenever the radii or Gagné's table change. Against #13, 13 of the 8,046 structures in the regression sets change code, every one from M14 to M13 and all FLAG either way: the CN 2 nitrites #64 sent to M14 (ICSD 422481 and 12 in the nitrate set), now within the borrowed band. ICSD 31824, a nitrite 24.4% under, stays M14. One site moves the other way without moving its structure: the Hg⁺ site at CN 4 in ICSD 412303 (+8.0%, beyond 7.7%), whose structure stays EXPUNGE (G4). No tier, index or GII changes. `VALIDATE_GATES()` tests 16 and 18 and `VALIDATE_PARSING()` test 53.
- **Brese and O'Keeffe's parameters for elements with one valence** (#13). Brown's compilation holds 368 Brese and O'Keeffe (1991) rows with the cation's valence unstated, and Eir used none. It now uses them for an element with one valence both in `common_oxidation_states.json` and in Gagné's surveys, at that valence, where nothing else gives the pair: 37 elements qualify, and 53 pairs for 11 of them (Ag, C, Dy, Er, Gd, Ge, Hf, Hg, Ho, In, Ta), to H (11), P (9), N (8), As (8), Te (7), Se (4), I (3) and Br (3), marked `valence_in_source`: `unstated`. The common-states table lists Nb, W, Ru, Bi and P with one valence each, but Gagné surveys two or more for each, so they are left out; the trial on #13 found one value serving two valences up to 69% out (Rh³⁺ +9 to +34%, Cr²⁺ +15 to +69%). `tools/audit_bv_table.py` checks each entry against Brown's row and the rule, and that every row the rule admits is in the table. Rock salt GdN with its valences stated, R1 before, is assessed. A file that states no valence, or 0, for such an element was "No M-X bonds found" (EXPUNGE, P) where these pairs had no parameters; it is now read at the element's one valence and assessed (HfN written Hf0+ N0+ comes out ACCEPT at Hf⁴⁺). Against #64, five of the 8,046 structures in the regression sets change: four from NOT_ASSESSED (R1) to FLAG (M13), now that their Ta⁵⁺, Gd³⁺ or Ho³⁺ sites are summed (ICSD 418487, Ta–I; 411695, Gd–Te; 414225, Ho–Te; 83859, Ta–Te), and one from FLAG (M13) to NOT_ASSESSED (R8): ICSD 81669, a Cs–Hf telluride, whose Te–Te bonds of 2.74 Å are read once its Hf–Te bonds are, as in any other polytelluride. Two more keep their verdicts and move GII: ICSD 254918 (EXPUNGE, G5), whose Hg²⁺ sites now count their bonds to N, and ICSD 59298 (R8). No file in the regression sets leaves EXPUNGE (P): the 20 that fail with "No M-X bonds found" fail on both branches. `VALIDATE_PARSING()` test 52.
- **The anion radii are Shannon's** (#64). `Data/shannon_radii.json` gave O²⁻ at CN 2, 3 and 4 as 1.26, 1.28 and 1.35 Å and F⁻ as 1.15, 1.17 and 1.19 Å, against Shannon's 1.35, 1.36 and 1.38 and 1.285, 1.30 and 1.31, and held radii Shannon does not tabulate: S²⁻ at CN 4 (1.70, which is the CN 6 crystal radius), N³⁻ at CN 6 (1.48) and Cl⁻ at CN 4 and 8 (1.81). They are corrected and the extras removed, so those lookups take the nearest tabulated CN, as for any other ion. The file's anion radii set #11's estimated bond lengths, looked up at the cation's CN; the per-site Shannon comparison (`shannon_diff`, `shannon_source` and the legacy `flag_type8`); and the coordination range of an anion-centred site, which the coordination screen and G7 read: S²⁻ and Cl⁻ now start at CN 6 and N³⁻ ends at CN 4. The radii screens use their own CN 6 values and are unaffected. Measured with Shannon's radii, #11's band is 15.7% (15.6% before). `tools/audit_radii.py` checks every anion entry against Shannon's table as pymatgen distributes it, and prints the 75 cation entries that differ from it (36) or are not in it (39), which #69 settles. Against #11 alone, 13 of the 8,046 structures in the regression sets change code, every one from M13 to M14 and all FLAG either way: nitrites, among them ICSD 422481, whose N³⁺–O bonds of 1.22 to 1.26 Å sit 17 to 19% under a Shannon sum of 1.51 Å (12 to 13% under 1.42 Å before). Shannon tabulates N³⁺ at CN 6 only, so a CN 2 nitrite is estimated from that radius. 75 more change evidence only: 57 tetrahedral sulfides of Cu, Zn, Cd, Fe, Mn, Ni, In and Ge now sit 11% under to 2% over their estimate (5% under to 9% over before), since S²⁻ at CN 4 takes Shannon's CN 6 ionic radius, 1.84 Å, in place of the crystal radius; 12 fluoroborates, judged on B³⁺ or Li⁺ at CN 4 to F, sit within 3% of their estimate (up to 8% before); five CN 2 nitrites move further under, four of them beyond the band but outside M14's eligibility rules (three measured above ambient, one half occupied) and the fifth, ICSD 31824, already M14 and now 24.4% under; and one Te⁴⁺–S at CN 3 moves closer (ICSD 424890).
- **An ion with no measured bond lengths is judged against an estimate, and flagged** (#11). G6 and M10 compare bonds with Gagné's measured lengths, which cover O and N only, so every sulfide, selenide, telluride and halide, and every oxide of an ion Gagné did not survey at its valence (octahedral Ni³⁺ among them), was NOT_ASSESSED (R3). `expected_bond_length` now estimates: tier 5 interpolates in valence between two of Gagné's valences of the same ion and anion, each measured or interpolated in CN (Ni³⁺ between Ni²⁺ and Ni⁴⁺), never beyond them and never from an end extrapolated in CN; tier 4, the sum of Shannon radii, follows. The band, `ESTIMATE_BAND` = 15.7%, is the 95th percentile of how far Shannon sums miss Gagné's means on the 593 configurations both cover, with Shannon's own anion radii (#64), and #68 splits it in three; valence interpolation from measured or CN-interpolated ends misses by 4.4% at the 95th percentile on the 19 it can be tested on (with ends extrapolated in CN it missed by 14.6% on 38, no better than the Shannon sum, so they are not used); for S, Se, Te and the halides it is chosen. An estimate flags but never expunges or certifies: a site judged against one is FLAG, M13 (`bond_lengths_estimated`) within the band and M14 (`polyhedron_size_off_estimate`) beyond it, with M10's eligibility rules; M13 is asked before M2, M3 and M9, whose tiers accept. R3 is left for a site with no estimate either, and says so, and for a site bonded to more than one kind of anion (`mixed_ligand_shell_not_estimated`): its expected length is taken for the first anion listed, alphabetically, so an estimate would not describe the shell. An anion-centred site gets no estimate. The Shannon fallback looked every anion but O up at 3−, so S, Se, Te and the halides had no estimate at all; they are looked up at the charge Eir gives them. New site columns `bl_estimate_band` and `bl_estimate_deviation`. Across the 8,046 structures of the regression sets, 1,853 change, every one from NOT_ASSESSED (R3) to FLAG: 1,531 to M13; one to M14, a nitrite whose N³⁺–O of 1.141 Å sits 19.6% under its Shannon estimate (ICSD 31824; these figures are from before #64, whose entry gives what it changes); and 321 to FLAG codes R3 had been asked ahead of (M6 147, M8 96, M4 62, M1 11, M5 4, M11 1). Among them are the eleven high-entropy spinels that state octahedral Ni³⁺ (ICSD 139581 to 139585, 176547 to 176550, 223248 and 223249). 37 stay R3: 29 with mixed shells and 8 with no radius to estimate from. `VALIDATE_GATES()` tests 15 to 17 and `VALIDATE_PARSING()` tests 50 and 51.
- **The one-page report lists the seventh geometry screen** (#60). 2.0.49 (#49) added position occupancy to the dataset summary, `n_screens_failed` and the screens figure, but the report's screen table kept six rows and said six; it now has the row, with the over-fill as its measure. The README, the notebook's introduction and the JOSS paper and its facets figure say seven, and the paper's test counts, platforms and AI disclosure are brought up to 2.0.49. No result changes.

### 2.0.49 – 24 November 2026

**Labels that over-fill one position are expunged; a dopant beside mobile ions is read as M11; a file with no site to assess is counted as failed; Gagné's sample sizes are named as polyhedra**

- **A file that yields no cation site is counted as failed** (#55). A file whose cations all go without an analysed shell produced no site rows and was marked a success, so a folder run left it out of every table and counted it as read and not failed, as 2.0.48 did. Two cases: O written on the cation orbit with the anion position empty, and ICSD 156683 (Sc₂CO, with C and O written on one position and every charge stated as 0). It is now a failure, with the reason "No cation site could be assessed: the analysis gave no cation a coordination shell" (`NO_SITE_REASON`), in the failed-files CSV and the batch's failed count, and `eir.check` gives the same reason. The shift test still reads a shifted copy with no site as inconclusive, as before. In the 35 regression sets this was one file, ICSD 156683, which two of the sets hold. `VALIDATE_PARSING()` test 49.
- **A dopant on a mobile ion's position is read as M11 when the mobile ions own the over-fill** (#50). Since 2.0.46 a close pair stands when its positions, all species together, sum to more than one, and M11 forgives only pairs of monovalent ions, so a higher-charge dopant sharing a partly filled mobile-ion position was G5 wherever the mobile ions over-filled the pair. ICSD 235896 (Al-doped Li₇La₃Zr₂O₁₂) was expunged for Al1–Li2 at 1.627 Å although Li alone fills that pair to 1.119, the over-fill M11 reads as positions not filled together. The pair is now set aside, as M11, when (a) the dopant's own occupancy plus the neighbour's position is within the alternatives allowance, (b) the monovalent ions alone over-fill the pair beyond it on positions M11 accepts, and (c) the dopant's occupancy is no more than that over-fill; H counts as monovalent in (b) and (c). The M11 evidence says why the dopant was set aside, under its own reason, `dopant_beside_mobile_ions`, and reads the dopant as sitting only where its neighbour is empty, which is what (a) shows; that holds where the mobile ions themselves sit above their floor. Where the dopant's position and its neighbour's are images of one position, (a) and (b) add the uncertainties, as the alternatives rule does for two images of one label. Across the regression sets, 15 verdicts change, all among 269 Li garnets: 13 EXPUNGE (G5) become FLAG (M11) (ICSD 19993, 140546, 235896 to 235900, 241475, 430574 and 431390 to 431393), and two become NOT_ASSESSED (R2; 136223 and 136227 give Zr²⁺). Those whose dopant position is full stay G5, as does parsing test 40, where the dopant makes the over-fill. `VALIDATE_PARSING()` tests 46 to 48.
- **Labels written at one position that over-fill it are expunged** (#49). Two labels a file writes at one position never met a gate: the bond finder keeps neighbours from 0.01 Å out and the packing scan skips pairs within 0.02 Å. `overfull_positions` (CELL 1) now sums each position's labels, H and D included, and tests the total by the alternatives rule's own allowance, the larger of 0.02 and three combined standard uncertainties, so rounding alone where the occupancies are fixed. Over that, the gate follows the labels: a cation and an anion G1, cations only G5, anions only G2, with the reason `position_overfilled` and the labels and the total as evidence (`position_overfull`, `position_overfull_code`). It is also a screen, `position_occupancy_plausible`, which the dataset summary, `n_screens_failed` and the screens figure count. A label written twice at one position, ACCEPT before, is G5 for a cation and G2 for an anion; a label overlapping its own symmetry image is not tested. Across the 8,046 structures of the regression sets, ten verdicts change. ICSD 14564 (O written on the cations' 4a orbit, total 1.932) goes from FLAG (M4) to EXPUNGE (G1). ICSD 19975 (a full Li1 written on the La 24c orbit), 154853 (Fe2 written at an image of Fe1's 2a) and 12813, 176514, 176515, 45742 and 45743 (mixed positions totalling 1.026 to 1.122) go from FLAG to EXPUNGE (G5). ICSD 181261 and 259172 (C and O written at one position) go from G7 to G1. Three entries already expunged (176516, 36943 and 45739) now give the over-fill as their evidence. `VALIDATE_PARSING()` tests 41 to 45.
- **Gagné's sample sizes are counted in coordination polyhedra, and say so** (#51). The bond-length table's `n_bonds` was the number of polyhedra: summed by source, it gives the published totals of polyhedra of five of the six source papers exactly, and times the coordination number their totals of bonds ([6]Ni²⁺: 242 octahedra, 1,452 bonds); the transition-metal table comes to one six-coordinate polyhedron more than its paper. The field is now `n_polyhedra`, the per-site column `bl_n_polyhedra` (was `bl_n_bonds`), and G6 and M10 say "polyhedra" in their evidence. Anything that reads `bl_n_bonds`, Huginn included, must read `bl_n_polyhedra`; the gates themselves fall back to `bl_n_bonds` when they reclassify output written before 2.0.49. G6 compares one polyhedron's shortest bond with the shortest Gagné found across n polyhedra, so the reason given for `MEASURED_MIN_SAMPLE` holds once the unit is the polyhedron, and 50 stays. The same check found references c and d attached to each other's paper (the non-metals were cited as the metalloids paper) and [3]Tl⁺ cited to the transition-metal paper; both are corrected, and the nitride reference gives its published version. No verdict changes. `tests/test_bond_lengths.py` checks the totals against the five papers.

### 2.0.48 – 19 November 2026

**Homopolar anion units are not assessed rather than expunged (R8); M12 says what the file holds as written**

- **R8 `homopolar_unit`** (NOT_ASSESSED, first in R, after G): a cation, H included, bonded to an anion unit, and the nearest cation to each unit atom, which catches a unit reached only through hydrogen bonds (the H of ammonium in an azide): the O–O of a peroxide or superoxide, the S–S of a disulfide or polysulfide, Se–Se, Te–Te, or the N–N of an azide or diazenide (#10). A unit is two atoms of one anion element inside the pair's bond window, at any occupancy, where the file states a charge for at least one of the two atoms and every charge it states is −1 or a fraction between −1 and 0, or the formula is at least 35% short of positive charge with every anion at its ordinary charge, every cation at the valence Eir assigns, every atom counted by the multiplicity the file states, and every element the formula names present in the model; the windows and the threshold are measured on the 7,004 ICSD entries of the 2.0.47 test sets. Eir's parameters describe the single ion (O²⁻, S²⁻, N³⁻), not the unit, which is why the sums are not assessed. G2 no longer reads a bond inside a unit, or a 1,3 contact across one longer than a bond (the azide's end-to-end N···N, 2.34 Å). A contact shorter than its window, a contact between two units, and a pair whose formula balances and whose file states no charge between −1 and 0 for it all keep G2, so broken entries are still expunged. Unit atoms get no anion-centred sum. ICSD 25427 (LiN₂ at 33 GPa), ACCEPT in 2.0.47, is R8, and so are the disordered superoxides and the molecular entries whose only cation is H (H₂O₂, D₂O₂, HN₃, NH₄N₃, N₂H₅N₃). Of the 6,949 structures the 2.0.47 test sets assess, 365 change, every one to R8: 333 from EXPUNGE (G2), 19 from ACCEPT, 10 from R3, 2 from R1 and 1 from ACCEPT_IMPRECISE; no other verdict moves. Kept on G2: azides with N–N at 1.06 Å and a disulfide at S–S 1.81 Å, shorter than their windows, and O–O contacts of 2.0 to 2.2 Å between peroxide units. Polytellurides that state Te −1.5 or −1.67 are not units by the stated charge, and their formulas are only 20 to 33% short. `VALIDATE()` tests 35 to 44 and gate test 14.
- M12's evidence says what the file holds as written: the number of images the stated coordinates give and how close the nearest two are, and that Eir used the special position. ICSD 213392 now reads "as written, 192 images, the closest two 0.0036 A apart". The verdict stays FLAG: the analysis stands for the structure the multiplicity names, and the evidence tells anyone loading the CIF elsewhere what they will get. No verdict changes.

### 2.0.47 – 18 November 2026

**Every fault the 2.0.47 checks found, fixed; five new codes; a name removed, and every threshold says where its value comes from**

Tested on 6,949 ICSD structures: the check set; the fluorites, pyrochlores and perovskites; 312 entries from earlier checks; and 19 sets exported to test these changes (nitrates, nitrosyl compounds, caesium and rubidium iodides, homopolar and polyanion compounds). 161 of the 6,939 structures 2.0.46 assessed change verdict, and ten files it could not finish now get one. Every change is listed by name in the description of the pull request that made it. Each fix that moves a verdict in these runs has a `VALIDATE()` test that fails on 2.0.46.

*New codes*

- **R5 `coordination_compound`** (NOT_ASSESSED, asked before G): a CO, NO, CN or nitro unit bonded through C or N to a metal. The ionic model cannot describe the unit, and G1, G2, G5 and G7 were condemning that reading rather than the entry. 58 of the 95 nitrosyl compounds that reach a verdict, every one EXPUNGE or stopping the batch before, and no other structure.
- **R6 `index_not_reproducible`** (NOT_ASSESSED): the checks cannot rebuild the reported index from the site table. This used to stop the whole batch; it now marks the structure, and fires on none of the 6,949.
- **R7 `symmetry_not_read`** (NOT_ASSESSED, asked first): the operations the CIF lists are not those of the group Eir reads, because gemmi does not know the setting by its symbol and Eir falls back to the standard one. ICSD 31299 and 31300 ('F 41/d d m Z') were expunged on G2 for a structure they do not describe; 39782 ('C 1 1 21/m') on G1.
- **P2 `multiplicity_mismatch`** (EXPUNGE): a fully occupied site's symmetry images do not number its stated multiplicity. ICSD 38769 (CoFe₂O₄, O stated 32, giving 8), which passed every gate, and 213536.
- **M12 `off_special_position`** (FLAG): a coordinate is off the special position its multiplicity names by more than its own rounding and three times its uncertainty. Eir reads the special position meant; the flag says the file does not. ICSD 213392 (CoFe₂O₄, 192 O per cell as written), 213396, 135344 and 154853.

*Faults fixed*

- The GII applies the site table's test of a CIF valence, so a declared zero, or a negative valence on an element that forms no anions, is replaced as the table replaces it. 23 structures declaring such valences had no index (R4): 15 are now ACCEPT, one ACCEPT_IMPRECISE, six FLAG on M1 and one on M8. One of the 15, ICSD 25427 (LiN₂ at 33 GPa, GII 2.27 v.u.), should not be; see Known limitations in the README.
- Each cation sees candidate neighbours out to 1.30 times its shortest anion contact, at least 4.2 Å and at most 6.0 Å, rather than a fixed 4.2 Å. Caesium iodides had kept only their bonds under 4.2 Å: 16 leave G7 for R3 (no measured bond lengths for bonds to I), one for R1, and ICSD 82934, a broken model G7 had been hiding, is EXPUNGE on G2. Every site whose shortest contact is under 3.23 Å is unchanged.
- G1's floor for N–O is 1.05 Å, just under the shortest N–O in a well-refined ordered structure (nitrosonium in NOHSO₄, 1.060 Å); every other pair keeps 1.20 Å, and so does the rule that decides which partial positions are alternatives. 44 nitrates, nitrites and nitronium salts leave G1: six ordered nitrates to ACCEPT (ICSD 297, 1685, 26639, 66710, 66711, 92596), 15 to M8 (short contacts, sodium nitrate at high temperature among them) and 10 to M10 (the nitronium salts), seven to NOT_ASSESSED (three nitrites among them) and six to another EXPUNGE gate.
- The anion-centred sums no longer take a cation for an anion: S(6+) in a sulfate is summed once, as a cation. 97 of 101 borosulfates had read `anion_only_deviates`; 41 of them now read `cation_and_anion_agree`, and 56 still deviate on their O, N or Cl sums.
- The half-lattice shift screen no longer proposes shifts for H or D; 114 of the check set's 121 proposals were on H. Two hydrogen-bonded entries move from G4 to G5, still EXPUNGE.
- G4 does not rest a verdict on a shift test that compared a coordination number Eir itself doubts. ICSD 430738 (Gd₃BO₃S₃) moves from EXPUNGE to ACCEPT, and nine perovskites (eight oxides and CsPbI₃) from G4 to G5 or G2, still EXPUNGE, now on a measured contact.
- On a position two anions share, `contact_anion`, `expected_contact`, `shortest_contact_ratio` and the uncertainty columns no longer depend on which species the CIF lists first, and the per-species screen sees both. One oxynitride (ICSD 51587) gains the uncertainty it had silently lacked and is ACCEPT_IMPRECISE.
- `bvs_diagnosis` reads `gii_recommended_value`. On the per-species `gii`, 583 of 1,173 sound structures in the check set read `cation_only_deviates`; now 114 of 1,187.
- A ligand at its centre's own position (N and O sharing a site in disordered nitrosonium and nitrate models) divided by zero and the file failed with no verdict; six such files now get one.
- The structure verdict quotes the worst of the sites failing a contact gate, on the measure that gate judges, rather than the last row; and G4's evidence names the shift it tested.
- `flag_all_error_types` cites Reeves-McLaren, *Dalton Trans.*, 2026, **55**, 2868. The README's Getting started clones the repository, so the example it checks is there.

*Thresholds*

- `MAX_JT_AXIAL_RATIO` 1.30 → 1.40, into the gap between bonded axials (to 1.33) and the next contact (from 1.50). `DISTORTED_BAV_MIN` and `DISTORTED_BAUR_MIN` are set on data, the 95th percentiles of the 389 ordered octahedra in sound structures of the check set (58.3 deg², 0.084); `is_distorted` marked 64% of them, and on 2.0.47's own run marks 9.7%. No gate reads either. `SPLIT_SITE_MAX` is removed: since 2.0.46 it decided nothing.
- Every named threshold now says where its value comes from (a reference, a calculation, a measurement on named data, or a value set by hand with what has since been checked) or is marked `UNSOURCED`. Six are still marked so, four of them cut-offs first named in this release. Every inline cut-off that can move a verdict is now named the same way, its value unchanged.

*A name*

- A personal name came back into two comments in CELL 1 during the 2.0.46 work. Both now describe the dataset; [docs/HISTORY.md](docs/HISTORY.md) records how it came back.

### 2.0.46 – 11 November 2026

Archived on Zenodo: https://doi.org/10.5281/zenodo.24138854.

**Faults found while packaging Eir, by running it on the corpus, and by a battery of CIFs written the way other programs write them**

- A run in which no file has an ICSD code (every Rietveld CIF checked on its
  own), or in which a file with a code has no author or journal, no longer
  stops in `flag_same_source_entries`. Such entries are groups of one.
- The packing gates leave out positions refined to zero occupancy, and any
  pair below the floor whose occupancies sum to one or less, which the model
  can fill one at a time. The rule used to stop at 1.20 Å. A sum over one
  is allowed 0.02, or three standard uncertainties of the occupancies as
  deposited where that is more, so a model over-full only within its own
  error bars is not expunged. The sum is of each position's occupancy, all
  the species on it together: compared label by label, a lithiated
  magnetite (ICSD 155030, Fe at 0.16 on 8a beside a 16c full of Li and Fe,
  1.82 Å away) and two cation-excess magnesium ferrites (67847 and 94870,
  Mg at 0.07 on 16c beside a full 8a) passed, and stay EXPUNGE (G5). ICSD 253190,
  253192 and 261554 (P2-type sodium layered oxides, Na 2b and 2d about
  1.70 Å apart) and 291603 (CrO2, Cr on octahedral and tetrahedral
  interstices) move from EXPUNGE (G5) to FLAG (M1).
- New gate G7, `coordination_incomplete`: a dominant site with fewer
  neighbours than the smallest coordination tabulated for it, summing to
  less than half its valence, is expunged. A CIF giving only the identity
  operation for Pm-3m SrTiO3 used to come out ACCEPT with a GII of 2.07.
  On 4,806 ICSD structures (1,881 spinels, 938 perovskites, 1,254
  pyrochlores, 733 fluorites) it fires once, on ICSD 69461, a record
  already expunged on G2.
- The packing scan is given the oxidation states the CIF states, so N(3-)
  or S(2-) beside oxygen is an anion rather than a cation. 2.0.45 tested
  their bonds against the cation floor and expunged ICSD 172231 and 51587
  (Mo-N, oxynitride pyrochlores), 14955 (Cd-S, an oxysulfide pyrochlore)
  and 84078 (Zr-S, a Zr(O,S)2 fluorite) on G5. Bond selection, likewise,
  no longer pairs two species the CIF states are anions: N-O, S-O, H-O,
  Se-S and Te-S were selected as bonds, found no bond valence parameters
  and left the structure NOT_ASSESSED (R1). A hydride sharing a position
  with oxygen (the fluorite oxyhydrides LnHO) is now summed with it, as the
  other shared anions have been since 2.0.44; where the pair has no
  parameters (Ho-H, Dy-H, Er-H), the site is NOT_ASSESSED (R1) rather than
  summed without it. A valence of zero, a pair with inverted signs and an
  element typed with both signs are left to the electronegativity rule, as
  before.
- Every type symbol and label is read one way (`parse_atom_symbol`), and the
  atom_site and atom_type loops are rewritten into ICSD's own form before
  anything else reads the file (`normalise_atom_types`; an ICSD file passes
  through unchanged). 2.0.45 summed an upper-case `SN4+` as Sn(2+), stopped
  the run on `CO2+` (a scan of every line read `O2+` as oxygen at +2),
  failed on `Mn2.5+`, dropped a file with no `_atom_site_type_symbol` column
  without recording a failure, and did not recognise deuterium. Labels are
  read against the formula, so `HO1` in Mg(OH)2 is hydrogen.
- One rule decides which species are anions where no valence is stated, in
  the packing scan and in bond selection alike: an amphoteric species is a
  cation beside a more electronegative O or F, or beside a more
  electronegative amphoteric species of another group (P or As against S),
  and otherwise an anion (a sulfoselenide, a chalcohalide, a nitride
  chloride). Two such anions are no longer paired as a bond.
- A hydride given only as a supplied oxidation state (`--ox H=-1`) is now
  summed where it shares oxygen's position.
- Hydrogen sites are summed and reported but gate nothing, so a hydroxide
  refined with its H located is no longer expunged on G1 for its O-H bond.
- A Zintl anion (Sn(4-), Sb(3-); the bond valence table has no parameters
  with Sn, Sb, Ge, Pb or Bi as the anion) fails with that reason, and the
  package reports it as NOT_ASSESSED (R1, `unsupported_anion`) rather than
  as an unreadable file.
- CELL 11 no longer stops on a table with no bond lengths.
- `bl_delta_mean`, `bl_ratio_min` and `bl_delta_min` are written for every
  site, null where not computable, so the summary no longer stops on a run
  with no measured minimum (ICSD 35327, CrO2, on its own).
- **A reading stage before anything else reads a file**
  (`read_cif_structures`, CELL 3). 212 CIFs written by thirteen other
  programs (FullProf, Jana2006, Jana2020, GSAS-II, EXPGUI, TOPAS, MAUD,
  VESTA, CrystalMaker, Materials Studio, pymatgen, and COD and AMCSD files)
  failed in a handful of ways, and no way belonged to one program, so each
  step tests the file for one feature and repairs that, whoever wrote it:
  - a bond list is set aside and bonds are computed from the positions, as
    for every ICSD entry. A loop of `?` placeholders (FullProf, Jana) left
    no bonds at all, and an author's partial list (a Jana2006 Sr3LiRuO6,
    Ru-O only) left Sr and Li out of the sums;
  - each data block holding atom sites is a structure of its own, reported
    as `<file>__<block>.cif`. Only the first block was read, and the first
    block FullProf and Jana write, `global`, holds no atoms. Two blocks may
    share a name;
  - a label used for several atoms (VESTA's `XX`, CrystalMaker's shared
    sites) is made unique;
  - an unquoted value of several words is quoted, and `data_` followed by
    a space is read. An item given twice with the same value is read once;
    one given twice with different values keeps its first, unless it
    defines the structure (a cell edge or angle, the space group, an atom
    site or atom type column), when the file is not read and the reason
    names the item and both values;
  - operations listed in an origin no table holds are moved to a tabulated
    setting, with every position moved by the same vector, which is the
    same structure exactly: CrystalMaker's majorite (AMCSD 0001231) lists
    I41/a with its origin half a lattice vector out, and stopped with "No
    M-X bonds found";
  - a file with no atom sites (a GSAS-II template), atom sites written as
    single items, Cartesian coordinates only, or a block with no cell is a
    failure that says so.
  Where anything changes, the file as read is written to
  `outputs/as_read/`, and every later cell reads it there (`cif_path_for`).
  An ICSD entry is read unchanged: all 4,807 in the four corpora pass
  through byte for byte. Who wrote, refined and deposited the file is
  recorded (`cif_written_by`, `cif_refined_with`, `cif_database`), with
  `cif_read_from`, `cif_block` and `cif_reading_notes`, and decides
  nothing: 101 of the 212 had passed through COD, which rewrites what is
  deposited.
- **A polyanion's own edge is not a packing contact.** Two ligands bonded to
  the same centre and closer than the 2.35 Å floor are not tested by G2,
  and the shortest such edge is reported as `polyanion_edge_min`. Each
  centre-ligand pair (C-O, N-O, B-O, B-F, Si-O, Si-F, P-O, P-F, S-O, Se-O,
  As-O, Cl-O; `POLYANION_PAIRS`) has a longest bond and a smallest
  ligand-centre-ligand angle, set above the longest bond in structures that
  pass every other gate (C-O 1.42 Å in a pyrocarbonate bridge, N-O 1.40 Å in
  an orthonitrate). The angle keeps a crushed polyanion on the floor: a CO3
  at 70° has a 1.47 Å edge from ordinary bonds. Calcite-type carbonates were
  expunged for their CO3 edge (2.2 Å), and NaPF6 or LiBF4 would have been
  for their F-F edges (2.26 and 2.25 Å). An edge at or above the floor, such
  as the O-O edge of a silicate tetrahedron in a spinel, is tested as
  before.
- **A halogen the CIF states is positive is a cation.** Cl, Br and I were
  anions whatever the file said, so each Cl-O bond of a perchlorate,
  chlorate or chlorite was read as two anions 1.4-1.8 Å apart: 42 of 49
  ICSD lithium, sodium and potassium chlorine oxysalts were expunged on G2,
  the anion-centred sums took Cl(7+) for an anion, and bond selection paired
  the alkali cation with Cl. Two species the file states are both positive
  are no longer a bond pair. An element the file types with both signs (a
  chloride perchlorate) is left as before.
- **G1 sets aside alternative positions.** A contact below the 1.20 Å floor
  between two positions whose occupancies sum to one or less, within the
  same allowance the packing gates use, is two orientations of one group
  rather than a bond, and is listed in `alternative_contacts_set_aside`. The
  anion-centred sums leave out the same pairs. 35 of 114 ICSD nitrates and
  nitrites carried such a pair, 29 of them NaNO2, NaNO3, KNO2 and KNO3.
- **A ligand that moves with its centre is weighted given the centre.** A
  bond inside a polyanion (a `POLYANION_PAIRS` bond) counts at the far end's
  occupancy over this site's, at most one, in the cation and anion sums
  alike, because wherever a nitrite's N is, its two O are too. Every other
  bond keeps the plain occupancy. ICSD 152184, NaNO2 with N and O each at
  0.5, summed N(3+) to 1.44 and was expunged on G7 for bonds it has. Where
  the conditional weights would give a centre more ligands than it can take
  (four for ClO4, six for SiO6), or a ligand more than two centres, the
  model spreads one group over more positions than any orientation fills,
  and the plain occupancies stand: high-temperature cubic NaClO4 (ICSD
  117375) would otherwise have summed Cl(7+) to 53. The ligands weighted
  given their centre are listed in `ligand_occupancy_conditional`.
- **Two monovalent cations may come closer.** The cation floor was measured
  on perovskites, pyrochlores and spinels and expunged Li2O and Li3N on G5
  for Li-Li contacts of 2.31 and 2.10 Å. A floor scaled by ionic radius does
  not separate these from the faults G5 exists for: Li3N sits at 1.38 times
  the radius sum, inside the 1.06 to 1.40 of the perovskites it condemns.
  Charge does. A pair of cations of charge one or less (an alkali metal
  whatever the file says) is held to 2.00 Å (`MONOVALENT_PAIR_MIN`); any
  other pair stays at 2.40 Å. The contact that decides, with its floor, is
  reported as `cation_cation_contact`.
- **Mobile ions on partly filled positions are a FLAG** (M11,
  `mobile_ions_close`), not an EXPUNGE: a contact below the floor between
  two monovalent cations whose positions are both partly filled, as the
  mobile ion of an ionic conductor often is, is read as positions never
  filled together, whatever the refined occupancies sum to. A full position
  beside it, or a cation of higher charge, still gives G5
  (`cation_contact_partly_occupied` says which). Li10GeP2S12 written by
  VESTA (Li 0.691 on positions 1.73 Å apart) leaves EXPUNGE, and is
  NOT_ASSESSED (R3) for want of measured Li-S lengths; no ICSD entry of the
  5,676 changes on it.
- **Molecular carbon is NOT_ASSESSED** (R1, `molecular_carbon`). Carbon
  bonded to C, H or N (a MOF linker, an organic or hybrid perovskite cation,
  a cyanide, a carbide's C2 unit) is outside what bond valence sums
  describe. 39 such structures among the 212 came out EXPUNGE on G7, G1 or
  G2, or failed; the reason now names the bond. A carbonate, or a carbide's
  isolated carbon, is assessed as before.
- **The bond valence table is checked against its sources.** 32 entries
  labelled Brown (2020) are in none of the 2009, 2011 and 2020 releases of
  Brown's compilation; all came from the hand-compiled table of 1.0, and
  none records a source. Fourteen of those pairs now take Brown's row by the
  merge rule (V2+-O 1.79 to 1.70 Å, Yb2+-O 2.08 to 1.989, Ni3+-O 1.70 to
  1.75, Hg+-O 1.74 to 1.90, Os4+, W4+, Tc4+, S2+ and six actinide pairs);
  eighteen have no Brown row and are removed (Pr4+-O, Re4+ and Re6+-O,
  U3+-O, Ag2+-O, Ra2+-O and others). Seventeen entries were Brown rows for
  an anion charge other than Eir's (Pr3+-Se(1-) used for Pr3+-Se(2-),
  Fe3+-C(2+) for C(4-)): two take the row at the ordinary charge and
  fifteen are removed; three more were not cation-anion pairs. 1,385
  entries to 1,349; the 36 removed are kept, with their values and why, in
  `Data/bvs_parameters_excluded.json`. Each entry now records
  `anion_charge` and `brown_code`, the loader leaves out one fitted for
  another anion charge, and `tools/audit_bv_table.py` checks the table
  against Brown's file.
- **Chen and Adams (2017) fill gaps and replace unpublished values.** Their
  softNC1 parameters (IUCrJ 4, 614, Table S1), fitted to 15,523 ICSD
  cation environments over the first coordination shell, enter by the same
  merge rule as any other published source: 105 for pairs nothing else
  covers (Re4+ and Re6+-O, Ag3+-O, Au+-O, Dy3+-S, Yb2+-S, many selenides,
  tellurides, arsenides and phosphides) and 73 in place of Brown's private
  communications (Ni3+-O, V2+-O, Co2+-S, Mn2+-S, Cr3+-S, P5+-F and others).
  Pairs fitted to fewer than three environments are left out. 1,349 entries
  to 1,454. On the ordered sites of the test sets that use a replaced pair,
  the median deviation from valence falls from 16.4% to 2.5% for Ni3+-O
  (the RNiO3 nickelates), 26.7% to 6.7% for Co2+-S, 20.5% to 5.2% for
  Ru6+-O and 14.4% to 9.8% for Cr3+-S. No verdict changes on the 4,806, the
  870 or the 200; the GII changes on 216 entries, nine of them ACCEPT or
  FLAG; three NOT_ASSESSED entries (two thiospinels and a telluride) move
  from R1 to R3.
  On the 212, two GaAs files move from R1 to R3, and Hf2S (pymatgen, a
  metal-rich subsulfide given Hf(4+)) from R1 to EXPUNGE on G7. Tried in
  place of Brese and O'Keeffe's extrapolated rows too, softNC1 was better
  for some pairs and worse for others, so those stay.
- **Equal-rank rows take the more recent fit; Np4+-O from Gilson and Burns
  (2021).** Where two published sources of equal rank differ, the table
  takes the more recent, unless Brown restricts it to a context ("from
  transition metal complexes"): Pu4+-O Diwu et al. (2010) in place of
  Zachariasen (1978), Sm2+-O Trzesowska et al. (2006), Cu3+-N Mahapatra et
  al. (1996). Np4+-O takes Gilson and Burns (2021), Coord. Chem. Rev. 445,
  213994, refitted on well-refined Np(IV) structures (R0 2.054 Å, b 0.417).
  No other published fit was found for Pr4+-O, U3+-O, Np3+-O or Ra2+-O,
  which stay R1. Six corpus entries change GII, all NOT_ASSESSED: NpO2
  0.2% to 2.5% from valence, PuO2 1.2% to 0.6%.
- A cation with no parameters for its anion at any valence is NOT_ASSESSED
  (R1). It used to be dropped, and a file whose only pair it was failed as
  unreadable: RaO, or W2C and Mo2C among the 212, which are now R1. An anion
  the table has nothing for (a Zintl anion, boron in a boride) is left out
  as before.
- On the 4,806 ICSD structures of the four sets no verdict changes. 44
  NOT_ASSESSED entries change their reason from R3 to R1: 37 Pr4+ oxides
  (31 fluorites, 6 perovskites), two U3+ pyrochlores, one Pm oxide and four
  spinels with ICSD's unspecified metal M. The GII changes on 152, of which
  10 are ACCEPT or FLAG: five LiNi0.5Mn1.5O4 and NiAl2O4 spinels (Ni3+),
  two Pr pyrochlores, two uranium fluorites and one LaVO3. Brown's values
  move the Os4+ and Tc4+ perovskites from GII 0.41-0.76 to 0.09-0.32; his
  Ni3+-O, a private communication and the only one he lists, puts the
  rare-earth nickelates RNiO3 at 3.4-3.7 for a valence of 3, where the
  unsourced 1.70 gave 2.9-3.2; Chen and Adams's published fit, below, now
  replaces it. On the 870 ICSD exports, five iodine azide
  entries that failed as unreadable now expunge on G2 with the other
  azides; on the 212, W2C and Mo2C are R1; on the 200, no verdict changes.
- The structural self-check scans its own notebook. It took the newest
  notebook in the folder that mentioned EIR_VERSION anywhere, so with Huginn
  3.9.3 beside it (which names the Eir version it reads) it scanned Huginn
  and reported every function missing, and in a folder of several Eir
  versions it could scan the wrong one. It now takes the notebook Jupyter
  names in JPY_SESSION_NAME, or else the newest whose code sets this
  EIR_VERSION. Found on NRM's first Windows run of 2.0.46, whose outputs on
  53 fluorites otherwise match the cloud run of the same commit in every
  column.
- The GII takes each label's element from its type symbol before its first
  letters. CrystalMaker labels the Si on majorite's octahedral position
  `MgOc2`; the index took magnesium's sum for it, and post-processing
  stopped on its own consistency check. ICSD labels lead with their element,
  so there the two agree.
- `eir.check()` on a file holding several structures returns one result per
  structure, including any that cannot be read, and the one-page report
  says how the file was read. A run in which nothing can be read still
  writes the failed-files table.
- On the 212: EXPUNGE 40 to 8, the ACCEPT tiers 57 to 75, NOT_ASSESSED 17
  to 65 (each with its reason), and "No M-X bonds found" 77 to 50, which
  are the elements, alloys and intermetallics, with no anion to bond to.
  On the 4,806 ICSD structures of the four sets nothing changes in any
  column: no entry needs the reading stage, none holds a polyanion edge
  below the floor or molecular carbon, and every label leads with its
  element.
- On 870 ICSD entries exported to test the halogen, alternative-position,
  conditional-weight, polyanion and lithium changes (polyanion salts,
  lithium oxides and nitrides, and anions bonded to each other):
  EXPUNGE 570 to 459, ACCEPT and FLAG 204 to 290, NOT_ASSESSED 72 to 97.
  Li3N 33 expunged to 3, Li2O and related lithium oxides 18 to 4,
  perchlorates, chlorates and chlorites 44 to 3, nitrates and nitrites 43
  to 22 (21 to NOT_ASSESSED: no measured N(3+)-O bond lengths), carbonates
  45 to 41. Peroxides, superoxides, disulfides, polysulfides and azides do
  not change (see the README's known limitations). On the 200 no verdict
  changes; on the 4,806 only the two magnesium ferrites under the packing
  gates; the G5 evidence of 26 entries now names the pair and its floor.
- 29 VALIDATE tests, four gate tests and 43 parsing tests in CELL 7b
  (`VALIDATE_GATES()`, `VALIDATE_PARSING()`, which need the gates defined),
  seventeen end-to-end parsing cases in `tests/test_parsing.py`, 29
  end-to-end reading cases in `tests/test_reading.py` and seven on the
  parameter table in `tests/test_parameters.py`, which fail on the commit
  before the table was corrected (552f19c). The new tests fail on
  2.0.45, apart from the controls: one parsing test and six of the
  seventeen cases, which 2.0.45 already got right. The first sixteen reading
  cases also fail on 2.0.46 as it stood before the reading stage, and the
  13 added or changed since (halogens, alternatives, polyanion limits,
  repeated items, the lithium floor, the conditional weight, positions and
  mobile ions) on 2.0.46 as it stood before them; one more is a control. On 200 ICSD
  entries the only verdicts that change are the four structures named under
  the packing gates; the sulfoselenide spinel 640368 stays NOT_ASSESSED
  (R1), now for the In-Se pair it has no parameters for rather than a Se-S
  "bond".

### 2.0.45 – 23 October 2026

**The standard continuous shape measure**

- cshm is now the continuous shape measure of Pinsky and Avnir as SHAPE
  reports it, minimised over translation, rotation, scale and every pairing
  of ligands with reference vertices (T-4, SP-4, OC-6, TPR-6), so the
  result is independent of ligand order and starting orientation.
- Reproduces the published distances (octahedron to trigonal prism 16.737,
  tetrahedron to square 33.333).
- Reported only: no tier, code or sum uses cshm.
- 24 VALIDATE tests.

### 2.0.44 – 19 October 2026

**Shared anion sites, per-label valences, a void guard**

- An anion position shared by two species (O/F, O/N, O/S) is summed over
  every species on it, each with its own occupancy, R0 and b.
- Where a CIF lists one element at two valences, each label is summed at
  the valence it reports.
- For soft-b ions (Os5+, Re5+) a shell stops at a 1.5x void when the
  contacts beyond it are longer than any bond Gagné records for that ion.
- 23 VALIDATE tests. On a 733-entry fluorite set and a 1,254-entry
  pyrochlore set, 95 structures change, each attributable to one of these
  three changes.

### 2.0.43 – 9 October 2026

**Fractional and unparameterised valences**

- A fractional valence (ICSD's U4+ 4.064) is checked at the integer
  valences either side, which the calculation already interpolates
  between. This matters for 73 entries of a 733-entry fluorite set.
- An integer valence with no parameters (Th5+) keeps its cation, so the
  site is reported as R1 by name.
- 19 VALIDATE tests.

### 2.0.42 – 6 October 2026

**Actinide valences**

- Bond-type selection checks parameters at the structure's own valences,
  so Ac, Pa, Np, Pu, Am, Cm, Bk, Cf and Po, which are absent from
  common_oxidation_states.json, are assessed wherever parameters exist.

### 2.0.41 – 27 August 2026

**Image-merge tolerance in ångströms**

- site_multiplicities merges symmetry images within an absolute distance
  rather than 0.02 fractional (0.17 Å in an 8.4 Å spinel cell), so a site
  close to a special position stays distinct from it.
- The Bond_Str columns reach the per-structure CSV.
- PGRM_IMPRECISE_SIGMA re-examined and kept; the note on vacancies
  clarified in three places; the nitride bond-length reference added.

Uploaded to GitHub on 14th September 2026.

### 2.0.40 – 26 August 2026

**Bond_Str indices completed**

- The Bond_Str indices use Eir's existing site_multiplicities, resolving a
  name clash introduced in 2.0.39.

### 2.0.39 – 26 August 2026

**The Bond_Str family of instability indices**

- gii_bondstr_old, _a, _b and _c, named for what Bond_Str prints, plus the
  occupancy-weighted discrepancy used before 1.7.5.

Completed in 2.0.40.

### 2.0.38 – 25 August 2026

**Cell parameter uncertainties**

- The cell's esds now reach the bond lengths, so structures with every atom
  on a fixed special position (all 503 rock salts in the WAGII set) carry
  the uncertainty of their cell.

### 2.0.37 – 25 August 2026

**The freeze version**

- PGRM_PREMODERN_YEAR moved from 1980 to 1950, by measurement.
- index_imprecise per structure and cn_shell_confidence per site.
- within_element_z, _flag and _n retired; IMPLAUSIBLE_FRACTION deleted.
- R4 no_index; wagii_sigma.

### 2.0.36 – 24 August 2026

**M10, polyhedron size against the ion**

- A fourth question about distance, and the first not about the shortest
  bond: is the whole polyhedron too small or too large for the ion in it?
  ICSD 160115 (Y2Sn2O7) has a regular SnO6 at 1.946 Å against Gagné's
  2.054(24) Å, and a BVS of 6.00 against 4.

### 2.0.35 – 24 August 2026

**One symmetry expansion throughout**

- The six places that expand the asymmetric unit into a neighbour list now
  share one routine, which wraps images into the cell and sizes the
  translation block to cover the full search sphere. The first version in
  the series to change the headline numbers.

### 2.0.34 – 24 August 2026

**Outputs/latest.txt**

- Each run writes latest.txt naming its version, stamp, output stem and
  structure count, so the newest results can be found without sorting
  filenames.

### 2.0.33 – 24 August 2026

**Gii_recommended_value follows the shell correction**

- gii_recommended_value is refreshed after the shell correction, so it
  always matches the index that gii_recommended names (186 of 3,291
  structures updated), with the original kept as
  gii_recommended_value_uncorrected. No tier count changes.

### 2.0.32 – 24 August 2026

**Shell correction extended to the site-averaged indices**

- apply_shell_correction recomputes the site-averaged indices as well as
  gii and wagii (ICSD 15787), keeping gii_site_averaged_uncorrected. 138 of
  151 withheld sigmas now resolve; coverage 3,266 of 3,291 structures.

### 2.0.31 – 24 August 2026

**ACCEPT_IMPRECISE**

- Sigmas for the site-averaged and recommended indices, so that the caveat
  tier covers the whole corpus, and the largest esd on any coordinate.
- ACCEPT_IMPRECISE, a caveat tier for sound structures whose index
  carries a large uncertainty.

### 2.0.30 – 24 August 2026

**Uncertainties from the deposited esds**

- Deposited standard uncertainties propagated to bond valence: bvs_sigma
  per site and gii_sigma per structure, with their sources and the number
  of refined parameters. No existing column changes.

### 2.0.29 – 24 August 2026

**Anion-centred sums in the parallel workers**

- The anion-centred sums run in the parallel workers, restoring
  gii_all_sites.

This version produced the frozen numbers for the three-family study: 3,291
perovskites, pyrochlores and spinels.

### 2.0.28 – 23 August 2026

**CELL 11 in parallel**

- CELL 11 parallelised, with one scheduler instead of three.

Superseded by 2.0.29, which restores the anion-centred sums in the
parallel workers; the equivalence harness identified the difference.

### 2.0.27 – 23 August 2026

**CELL 9 in parallel**

- The batch runs over as many workers as the machine supports: CELL 9
  went from 20 min 58 s to 3 min 19 s with seven workers.

### 2.0.26 – 23 August 2026

**Faster merging of duplicate points**

- Three linear scans for "is there already a point within tol of this one"
  replaced; outputs proved identical by an equivalence harness.

### 2.0.25 – 23 August 2026

**Named caveat tiers**

- ACCEPT_HOMOVALENT and ACCEPT_HETEROVALENT, so the tier says what the
  caveat is and anyone can filter on it.
- gii_recommended; one definition of the tier list.

### 2.0.24 – 23 August 2026

**A progress feed for CELL 11**

### 2.0.23 – 23 August 2026

**M8 and the shell correction refined**

- M8 applies to the dominant species on a site.
- apply_shell_correction recomputes the distance ratio.
- M8 defers to cn_fault where that is already set.
- Parameters looked up for the actual anion.

### 2.0.22 – 23 August 2026

**M8 and G6**

- M8 shortest_contact_implausible, the bond-valence distance screen, as a
  flag rather than a gate.
- G6 contact_below_measured_minimum, against Gagné's measured minima, as a
  gate.

### 2.0.21 – 22 August 2026

**Correct shells that reach the second sphere**

- apply_shell_correction() replaces the sum only where all three hold: the
  shell reached the outer sphere, Gagné measured the boundary for that ion
  configuration, and an adaptive sum exists.

### 2.0.20 – 22 August 2026

**Shells that reach the second sphere**

- Li on the spinel 8a site has four oxygens near 2.0 Å and twelve beyond,
  and the shell was reaching into the second sphere. A spread test now
  marks cn_fault = shell_reaches_outer_sphere. Measured on 938
  perovskites, 472 pyrochlores and 1,881 spinels.

### 2.0.19 – 22 August 2026

**Formula labels in the batch feed**

- Formulae shown in full up to 20 characters, and a shortened one ends in
  '~'.

### 2.0.18 – 22 August 2026

**A batch feed that names the file first**

- Each file's block now starts with its name, distinct markers separate
  steps from results, and the full per-site stream goes to a log.

### 2.0.17 – 22 August 2026

**Flagged and tested sites counted separately**

- n_within_element_flagged counts flagged sites (204 on the pyrochlores),
  and n_within_element_tested reports how many could be tested.

### 2.0.16 – 22 August 2026

**Two new columns exported**

- A new column renamed to keep it distinct from the existing
  gii_all_sites; both new columns reach the CSV; a guard checks for name
  collisions.

### 2.0.15 – 22 August 2026

**Contact floor applied before the sum**

- The absolute contact floor is applied before the shell and sum are
  built, not recorded afterwards.
- Fd-3m origin choices 1 and 2 checked and confirmed.
- The cation floor no longer applies to hydrogen; an explicit import gemmi
  in CELL 1.
- The summary describes the radii-ratio screen's role more precisely.
- Six new tests; all 16 built-in tests pass.

### 2.0.14 – 22 August 2026

**Packing screen refinements**

- The pair filter and the distance bucket now agree.
- The search window (rmax = 4.0 Å, scaled for oxides) is stated
  explicitly.
- Exceptions in the screen are reported rather than returned as empty
  results.

### 2.0.13 – 22 August 2026

**Cell-by-cell audit; new introduction**

- PGRM gates replace the BVS-derived tier throughout; cation-cation
  packing floor; measured bond lengths; the adaptive shell boundary
  exported.
- Normaliser translations and origin-choice offsets derived from the space
  group rather than hard-coded.
- A per-structure table and four figures.
- Every bare except narrowed, five duplicated definitions consolidated, the
  Huginn export retired.
- A new introduction: what Eir asks, in what order, and why.

### 2.0.13 (as first built) – 22 August 2026

**Eir 2.0.13, first build (with 2.0.11 and 2.0.12)**

- 2.0.11: tiers are no longer derived from the BVS; this cell computes
  evidence and PGRM classifies it afterwards. Read failures are recorded
  and reported.
- 2.0.12: a structural self-check cell (1c); the cation-cation packing
  floor used as a gate (59 structures across three families, 19 of them
  seen by no other screen); the anion's free positional parameter reported.
- 2.0.13: the geometric eccentricity and the bond-valence vector sum
  reported as separate quantities.

2.0.11 and 2.0.12 were never saved as files of their own.

### 2.0.10 – 22 August 2026

**One verdict per structure**

- The A-to-F quality tier and the INCLUDE / CAUTION / EXCLUDE
  recommendation, derived from the BVS and GII, retired in favour of the
  PGRM gates, so each structure carries a single verdict. CELL 10 reports
  provenance and oxidation-state alternatives.

### 2.0.9 – 22 August 2026

**PGRM integrity gates**

- Four facets asked in order, the first failure stopping the assessment:
  Parse, Geometry, Reference, Model. Severity is decided by the geometry
  before any chemistry is read, so a structure with a physically
  impossible contact (ICSD 220506 has a La-O contact of 1.008 Å) is
  identified as such rather than judged by the sum it produces.

### 2.0.8 – 22 August 2026

**Interpolate across CN; seed from the canonical shell**

- Expected lengths interpolated across coordination number, as for the bond
  lengths themselves (30 of 77 test sites had fallen through to the fit).
- The adaptive shell is seeded from the canonical shell. Seeded from the
  gap shell, Mn in ICSD 11616 stayed at CN 2 with a BVS of 7.21.

### 2.0.7 – 22 August 2026

**Adaptive bond-valence cut-off, reported**

- An adaptive cut-off, reported but not canonical; a single cut-off had
  given Li+ a coordination number of 16.

### 2.0.6 – 22 August 2026

**Half-lattice shift screen generalised**

- Allowed translations derived from each structure's own symmetry; groups
  that admit too many (P1 and the like) stand the screen down.
- Each site compared at its own CN rather than an assumed six.
- Named fields in place of a positional tuple, and the screen reports
  whenever it stands down.

### 2.0.5 – 21 August 2026

**Observed against measured bond lengths, reported**

- Each bond compared with Gagné's measured range in ångströms. Reported,
  never flagged: an extreme-value screen needs large samples, and the
  high-CN configurations are exactly the small ones.

### 2.0.4 – 21 August 2026

**Measured bond lengths; measurement tools**

- Expected bond lengths from Gagné's survey, with Shannon additivity as the
  flagged fallback (bl_source says which).
- A measurement-tools cell that changes no result: each tool answers a
  question about the analysis by measuring it.

### Data – 21 August 2026

**Add Gagné's measured bond lengths**

Mean bond lengths from refined inorganic structures, per ion
configuration, aggregated by O. C. Gagné (596 configurations, 202 ions,
bonded to O2- and N3-). Source and references are recorded in the file's
_metadata block.

### 2.0.3 (revision 4b) – 21 August 2026

**Radii-ratio threshold follows the new shell**

- Under the bond-valence shell perovskite A sites sit at CN 12, not 8 or 9,
  so the radii-ratio threshold's slope with CN was re-derived rather than
  carried over.

### 2.0.3 – 21 August 2026

**The bond-valence coordination shell**

- The canonical shell is every neighbour reaching BV_SUM_CUTOFF, an
  absolute distance per ion pair, rather than the largest gap; the
  ECoN-weighted sum, which needs no shell, is reported beside it.
- An absolute contact floor is tested before anything else (rule 1), and a
  site with no parameters leaves a record (rule 2).
- CIF bytes repaired before gemmi sees them (rule 0); parse failures keep
  their reason; bare excepts narrowed.

### 2.0.2 – 21 August 2026

**Anion engine, new screens, dual shell**

- Anion-centred BVS engine: multiplicity-weighted means, the worst site and
  what coordinates it, a bond-valence (not distance) termination.
- Anion-anion packing screen; anions decided from the structure rather
  than a fixed list.
- Coordination plausibility (missing bonds) and half-lattice shift screens;
  each shift proposal is applied to a copy and the analysis re-run
  (CELL 13b).
- Coordination shell guard: the gap CN is kept only where ECoN agrees, and
  a dual-shell sum over the full distance shell is reported beside it.
- Radii-ratio screen rewritten on the full Shannon table (the old table had
  no lanthanides) with a CN-dependent threshold.
- Sites refined to zero occupancy excluded from the GII.
- WAGII and site-averaged GII, with the index to quote chosen per
  structure; the A-site radii override retired.
- Cell 1b renumbered so that two cells can no longer both be "CELL 2"; a
  self-check confirms each cell completed.

### 2.0.2 (first cells) – 17 August 2026

**Eir 2.0.2, first cells (saved as Eir_2_0_1 (6))**

- The first 2.0.2 changes, added to the 2.0.1 notebook, starting with how
  the coordination shell is decided: in the broad, distorted shells of
  perovskite A sites the largest gap in the bond list is not always the
  shell boundary.

### 2.0.1 – 14 August 2026

**Rebuilt on a single gemmi parse**

- pymatgen removed; one gemmi parse feeds everything.
- Native per-site geometry schema: coordination geometry, distortion
  indices, polyhedral volume, off-centring, bond-valence vector sum and
  continuous shape measure.
- Within-element outlier pass, and the per-polyhedron geometry file written
  from the native columns.

The same code was saved again as "Eir_2_0_1 (5).ipynb" on 17th August.

### 2.0.1 (working copy 4) – 14 August 2026

**Native geometry**

- Native per-site geometry: ECoN, shell CN, bond angles, geometry
  classification and distortion indices, computed without pymatgen.

### 2.0.1 (working copy 3) – 14 August 2026

**Quiet output by default**

- VERBOSE switch: the per-structure debug stream is off by default; result
  lines, deviation warnings and the 3D views are always shown.

### 2.0.1 (working copy 2) – 14 August 2026

**Structure-type analysers removed**

- The spinel and other structure-type analysers taken out of Eir.

### 2.0.1 (working copy 1) – 14 August 2026

**The rebuild begins**

First of the copies saved on 14th August 2026, the day of the rebuild on a
single gemmi parse.

### 2.0.0 – 13 August 2026

**A general structure assessment**

- A new assessor that reports geometry true of any structure and makes only
  the judgements that are pure physics. Structure-type judgements are left
  to a structure-aware tool downstream (Huginn).
- Large A-site cations handled correctly by geometry_plausible.
- A per-polyhedron geometry table written for downstream tools.

## Eir 1.x series

### 1.8.9 – 11 August 2026

**Last of the 1.x line**

- Symmetry images deduplicated by true separation rather than snapped
  coordinates, so images either side of a grid boundary merge correctly.
- Each anion species tested against its own radius in the radii screen, so
  sulfides and other non-oxides are screened on their own terms.
- Per-atom CIF valences reach the batch as well as single structures.

### 1.8.8 – 28 July 2026

**Rounding; distinct column names**

- Values rounded before they are stored or compared.
- Core columns renamed core_* so that they stay distinct from the
  post-processor's columns of similar meaning.

### 1.8.7 – 27 July 2026

**Charge-balance tolerance; EIR_VERSION**

- Charge-balance tolerance raised from 0.01 to 0.05, so formulae quoted to
  two decimals (Na0.67Ni0.33Ti0.67O2 computes to 4.0100) balance within
  rounding, while an imbalance of a third of a valence unit is still
  caught.
- A single EIR_VERSION constant at the top of the notebook.

### 1.8.6 – 27 July 2026

**Clearer handling of unusual CIFs**

- CIFs that declare only _space_group_IT_number are read.
- A site with no bonds is reported as such, not as a CIF parse error.
- A negative occupancy is reported as a data error rather than clamped to
  zero.
- The viewer falls back to the first coordination shell.

### 1.8.5 – 27 July 2026

**Built-in validation suite; rebuilt site viewer**

- VALIDATE(): reference structures with answers known by hand, generated
  on the fly and self-calibrating, so that parsing, symmetry expansion,
  coordination, the sum, the GII and occupancy weighting are tested
  independently of the parameter file. Run it after any change.
- The 3D viewer draws the polyhedron Eir actually counted, with the
  distance on each bond and the next neighbours shown faintly.

### 1.8.4 – 27 July 2026

**CIF valences used in bond classification**

- Element-level valences from the CIF are passed to classify_bond_pair, so
  its explicit-valence rule is used in preference to the electronegativity
  heuristic.
- Geometry fields record which ligand species they describe.
- Shannon radius lookup with fractional valences. That lookup was written
  for 1.8.3, which does not survive as a separate file.

### 1.8.2 – 27 July 2026

**Diagnosis detail, all-site GII, in-run percentile**

- bvs_diagnosis_detail splits both_deviate on whether any polyhedron is
  distorted, separating Jahn-Teller strain from structural or data faults.
- gii_all_sites, the all-atom convention, beside the cation-only gii.
- gii_percentile_in_run: each structure's place within its own dataset,
  since the 0.20 v.u. rule of thumb does not hold for over-constrained
  families such as spinels.

### 1.8.1 – 27 July 2026

**Numbered cells; ECoN; observational diagnoses**

- The notebook reorganised into thirteen numbered cells.
- max_bond_distance raised from 3.5 to 4.2 Å. At 3.5 Å the shell boundary
  in layered oxides often lay outside the candidate list; on a
  142-structure test set this corrected 122 of 965 cation sites to CN 6.
- Hoppe's effective coordination number (ECoN), a Shannon-radii
  plausibility test, and observational labels in place of the interpretive
  bvs_diagnosis. Thresholds are written to cfg_* columns, so every output
  CSV records how it was made.

### 1.8.0 – 27 July 2026

**Anion-centred bond valence sums**

- The sum at each anion site, over its neighbouring cations, weighted by
  cation occupancy and with no gap cut. A cation-only BVS cannot tell a
  parameter offset from real strain; the anion sum can.
- Symmetry images merged by a 0.02 Å distance tolerance, not a grid, and
  only within a label, so both species on a mixed site survive.
- Self-test on two generated CIFs.

### 1.7.5 – 27 July 2026

**Hand-calculated test of the GII correction**

- _test_gii_fix(): three sites worked by hand. All fully occupied, GII =
  WAGII = 0.1354 and gii_legacy = 0.0800; with the Na sites half occupied,
  GII is unchanged and WAGII = 0.1392.

### 1.7.4 – 27 July 2026

**Jahn-Teller axial recovery; GII to the published definition**

- For strong Jahn-Teller octahedral cations the largest gap in the bond
  list is the equatorial-axial gap. The axial pair is now restored when it
  sits within MAX_JT_AXIAL_RATIO of the equatorial mean, while genuine
  square-planar and square-pyramidal sites are left alone.
- GII and WAGII now follow the published root-mean-square definitions
  (Salinas-Sanchez et al., J. Solid State Chem., 1992, 100, 201). The index
  reported under that name by earlier versions, a valence-normalised mean
  absolute deviation (sum|S - V| / sum V), is retained as gii_legacy for
  comparison with earlier results. The code labels this change 1.7.5; it
  was first saved in this file.

### 1.7.3 – 24 July 2026

**Generalised anion positional parameters**

- Anion positional parameters generalised beyond the spinel u, with u_eff
  checked for every space group.

### 1.7.2 – 17 May 2026

**Anti-site disorder; repeat entries from one paper**

- A minority species is no longer EXPUNGEd when the same element is the
  majority on another site (anti-site exchange, e.g. Na/Ti between layers).
- A dataset-level pass flags several entries from the same source paper.

### 1.7.1 – 13 May 2026

**Version number only**

No change to the analysis: the title and a blank line.

### 1.7.0 – 10 May 2026

**Data integrity tiers (ACCEPT, FLAG, EXPUNGE)**

- Every site and structure is given a tier for how far its BVS can be
  trusted.
- Site occupancies extracted and minority species identified.
- New columns: integrity_tier, flag_reason, occupancy, is_minority_species,
  and a structure-level tier summary.
- Version banner updated (it still read 1.5).

### 1.6.1 – 7 May 2026

**CIFs in the reverse rhombohedral setting**

- Older ICSD CIFs written in the reverse (HR) setting are relabelled and
  their symmetry operators regenerated from the space group number, so that
  gemmi can read them.

### 1.6 – 24 April 2026

**Fractional valences; non-stoichiometric spinels**

- Fractional valences kept (Mn 3.5 in LiMn2O4), preferring the _atom_type
  loop value over the symbol.
- Bond valence parameters interpolated between the neighbouring integer
  valences.
- Spinel inversion computed only for stoichiometric AB2X4; other
  compositions report the site distribution instead.
- Duplicate structural parameter columns consolidated;
  B_site_small_cation_fraction added.

### 1.7 draft – 20 April 2026

**Pre-flight checks and a visual summary (not continued)**

- Pre-flight cell: Python and library versions, data files and CIF format
  detection, before any batch is run.
- A visual summary report: figures and a structured text summary.

Development carried on from 1.6 instead (1.6.1, then 1.7.0), so this draft
sits on its own tag, v1.7-draft, and was never merged.

### 1.5 – 1 April 2026

**Flagging refinements**

- The Type 6 (pre-modern structure) flag now fires as intended.
- Type 5 disorder detection reads the occupancy string.
- Element symbols parsed in full from formulae, so Sr, Si, Sm and Sc are
  no longer read as sulfur.
- Oxidation-state logging made robust; one version string throughout.

### 1.4.2 – 31 March 2026

**Per-atom valences for mixed-valence structures**

- Per-atom valences from the CIF take priority, so Fe2+ and Fe3+ on
  different sites are summed separately; valence_source records where each
  valence came from.
- The GII iterates over site labels rather than elements.
- WAGII, the occupancy-weighted index, reported beside the GII.
- Type 8 flag: Shannon radius deviation above 7% on fully occupied,
  single-cation sites.
- ICSD citation fields that run over several lines (long journal names) are
  parsed correctly.

### Data – 31 January 2026

**Add the Fe4+-O bond valence parameters**

Fe(IV)-O, R0 = 1.78 Å, b = 0.37 (Brown 2009, Table 2). 1,385 pairs.

### 1.4 – 30 January 2026

**Oxidation states from the CIF; Type 7 flags; spinel parameters**

- Oxidation states read from the CIF (_atom_type loop, or symbols such as
  Fe3+), with a charge-balance check.
- Type 7 flags for missing or ambiguous valences, flags for Types 2 to 6 per
  structure, and a CSV of problem files for review.
- Spinel analyser: anion u parameter, cell parameters and Wyckoff symbols
  with multiplicities.

### 1.3 – 28 January 2026

**4+2 Jahn-Teller octahedra and real site occupancies**

- A CN 4 result with two further bonds within 25% of the first-shell mean
  is recognised as a 4+2 Jahn-Teller octahedron and counted as six.
- Occupancy strings built from the CIF's own occupancies rather than an
  equal split between the species on a site.
- Each cation-anion pair checked for parameters before it is used.
- Optional structure-type analysers (cell 3.5).

### 1.2 – 16 December 2025

**The version published with the rock salt study**

- Measurement temperature and pressure read from each CIF (pressure in kPa,
  as the CIF standard has it) and classified, so that ambient-condition
  structures can be separated from the rest.
- Bond selection across several anion types, using the merged parameters.
- Fixes: each element matched to its own label on mixed sites;
  'poor_metals' renamed 'post_transition_metals'.

This is the code behind Reeves-McLaren, Dalton Trans., 2026, 55, 2868
(DOI 10.1039/D5DT03003J): 840 rock salt structures from the ICSD.

### 1.1 – 8 December 2025

**Config files, 3D site viewer, adaptive gap detection**

- Oxidation states from a config.json in the CIF folder, so a batch runs
  without prompts; interactive entry remains the fallback.
- py3Dmol view of any site whose BVS deviates by more than 30%.
- Adaptive gap detection for Jahn-Teller distorted sites (Mn3+, Cu2+), and
  Jahn-Teller ion detection.
- ICSD publication metadata and a geometry validation step in the output.

### Data – 8 December 2025

**Merged bond valence parameters (1,384 cation-anion pairs)**

Gagné and Hawthorne (2015) merged with Brown's 2020 compilation, keeping
for each pair the best-graded source: Gagné and Hawthorne first, then Brown
and Altermatt (1985), then Brese and O'Keeffe (1991). 1,384 cation-anion pairs over 17 anions, against 168
metal-oxygen pairs before, which is what made the halides and chalcogenides
of the rock salt study assessable.

The file was created on 8th December 2025 and next changed on 31st January
2026. The content committed here is from a copy taken on 19th December
2025, the closest surviving copy.

### 1.0 – 5 December 2025

**Bond valence sum analysis of ICSD and GSAS-II structures**

- Batch bond valence sums (BVS) and global instability index (GII) for a
  folder of ICSD CIFs, or GSAS-II refinement output (.lst with its .cif).
- Coordination number from gap analysis of the sorted bond list, with a
  0.05 Å minimum gap.
- Mixed and partial occupancy on a site (e.g. Cr0.8Ti0.2).
- Symmetry expanded over a 3x3x3 supercell so that atoms on special
  positions in R-3m and P6_3/mmc are handled correctly.
- Data/ holds the Shannon radii, common oxidation states and element
  categories (unchanged since August 2025) and the 168-pair metal-oxygen
  bond valence parameter set that preceded the merge of 8th December
  (it survives as bvs_parameters_deprecated.json).

The development versions before this one (0.1 to 0.4: GSAS-II only, mixed
occupancy, first ICSD support, a supercell experiment) were not kept.
