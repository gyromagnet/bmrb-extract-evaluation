# Agent instructions

Follow POLICY.md for document ownership. Use `just help` for tooling and
`just fix` before commits; `just check` and `just build` are acceptance gates.
Keep corpus provenance and original bytes; do not equate native acceptance with
scientific validity. Remote submissions need explicit operator authorization.
Keep credentials and generated run artifacts out of Git. Use specific types,
preserve test coverage, and keep scientific library logic out of hosted clients.

Treat `supporting-records/` as the canonical source/packet/attempt/assessment facts.
Use `just review-check` for changes affecting the review corpus and `just review-build`
for offline exports. Do not hand-edit generated case READMEs or review summary CSVs.
