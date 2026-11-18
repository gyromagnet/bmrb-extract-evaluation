# Agent instructions

Follow POLICY.md for document ownership. Use `just help` for tooling and
`just fix` before commits; `just check` and `just build` are acceptance gates.
Keep corpus provenance and original bytes; do not equate native acceptance with
scientific validity. Remote submissions need explicit operator authorization.
Keep credentials and generated run artifacts out of Git. Use specific types,
preserve test coverage, and keep scientific library logic out of hosted clients.
Evaluate the existing PDBj/BMRB.io instances; do not modify upstream
`yokochi47` repositories or replace their converter behavior. Run local
controls with the pinned official upstream image, not the previous fork.
Log every upstream or hosted issue in `UPSTREAM_ISSUES.md`, separating
confirmed software defects from input validity, deployment uncertainty
and scientific-review candidates. Automated checks are not scientific
approval: scientific verdicts require manual review of original inputs
and actual outputs following `docs/SCIENTIFIC_REVIEW_PROTOCOL.md`.
