# MAXIT cannot read binary dictionary resources

**Classification:** observed deployment failure; permission cause hypothetical.

BMRB production conversion 8900029 logs missing ndb_tokens.odb, space_group.odb and ndb_cif.odb. The 26-case campaign recorded analogous model failures.

## Minimal reproduction / evidence replay

```sh
python issues/reproduce.py maxit-dictionary-access
```

**Expected:** Replay confirms the error. The included minimal Dockerfile demonstrates why recursive chmod 644 on directories prevents non-root traversal.

**Limits:** The Dockerfile reproduces the permissions mechanism, not the deployed root cause. The live image's resource inventory and effective permissions have not been inspected.

**Source:** [scientific-review/README.md](../../scientific-review/README.md).

## Minimal permissions mechanism (Docker)

The actual [MAXIT image Dockerfile](https://github.com/yokochi47/maxit-ccd/blob/main/Dockerfile) contains the same recursive `chmod -R 644 data/binary` operation. The included Dockerfile creates one dummy dictionary file and runs as an unprivileged user:

```sh
docker build -t bmrb-maxit-permission-repro -f issues/maxit-dictionary-access/Dockerfile .
docker run --rm bmrb-maxit-permission-repro
```

Expected: the container exits nonzero because the non-root process cannot traverse `/opt/maxit/data/binary`. This proves the POSIX permission mechanism only. It does **not** prove that the production container has the same modes or that missing files are not a separate problem.
