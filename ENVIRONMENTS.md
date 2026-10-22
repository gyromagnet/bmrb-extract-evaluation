# **BMRB Extract** environments

## Hosted instances

- **BMRBj:** https://bmrb-extract.pdbj.org
- **BMRB:** https://dev.extract.bmrb.io

Versions are retrieved from each service's `/api/versions` endpoint. Repeat it using using the `just corpus_versions` from `josephcourtney/bmrb_extract_backend`.

## Component Versions

Date: **2026-10-22**.

| Component                 | BMRBj      | BMRB       | Local BMRBj candidate | Local BMRB |
| ------------------------- | ---------- | ---------- | --------------------- | ---------- |
| MAXIT                     | 11.400     | 11.400     | 11.400                | 11.400     |
| NMR utility               | 5.4.4      | 5.4.1      | 5.4.4                 | 5.4.1      |
| PDBx dictionary           | 5.417      | 5.417      | 5.417                 | 5.417      |
| Coordinate CCD            | 2026-10-17 | 2026-09-26 | 2026-10-17            | 2026-09-26 |
| NMR CCD                   | 2026-10-10 | 2026-09-26 | 2026-10-10            | 2026-09-26 |
| Chemical-shift statistics | 2026-10-14 | 2026-10-01 | 2026-10-09            | 2026-10-01 |

Exact hosted image digests and worker configurations are currently unknown.

The local profiles are **approximations**, not verified copies of the hosted deployments.
