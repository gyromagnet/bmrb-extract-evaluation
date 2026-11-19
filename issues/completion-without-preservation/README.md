# Completed conversion despite missing scientific content

**Classification:** observed workflow/validation gap.

The PDBj 1PQX session reports completed execution and a warning-level NMR report, while its downloaded file lacks all three scientific loops.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py completion-without-preservation
```

**Expected:** Completed conversion status coexists with lost scientific observations.

**Limits:** The report contains ten chemical-shift warnings; this is not a claim that the service reported zero warnings. It did not identify missing output categories.

**Source:** [scientific-review/cases/nef-1pqx/README.md](../../scientific-review/cases/nef-1pqx/README.md).
