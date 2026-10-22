1. Missing chemical-shift loop
 - The input fixture [`test_files/synthetic/positive/chemical_shifts/nmr_star/assigned_shifts.str`](test_files/synthetic/positive/chemical_shifts/nmr_star/assigned_shifts.str) contains four `_Atom_chem_shift` rows.
 - PDBj conversion `8000200` reported that the mandatory `_Atom_chem_shift` loop was missing, while tested local profiles returned `OK`.
 - The root cause and raw PDBj output contents are not yet established; this is an unresolved discrepancy, not a confirmed converter defect.
