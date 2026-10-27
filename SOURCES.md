# Code and asset provenance

The evaluation modules and their tests were relocated from
`bmrb_extract_backend@b0ff3d0e3a1761dc29bfae851480de516237af7e`:
`scripts/corpus_*.py`, `scripts/collect_bmrb_packets.py`,
`scripts/nmr-packet-suite/`, and `tests/test_corpus_*.py`.
The duplicate collector had identical bytes and now has one implementation.
Existing documentation under `docs/` and synthetic packet examples under
`examples/packets/` came from that same revision. The backend's LGPL-3.0-only
license is retained in LICENSE.md; this is not a new license grant for external
corpus assets. Their original manifests and provenance remain authoritative.

Refactoring changes package imports, configurable roots, CLI boundaries and
validation integration. Packet execution additionally checks input hashes and
sizes before invoking a client. Collector declarations now have explicit types.
Scientific preservation scope and fixture content are unchanged.

Corpus table formatting also incorporates the outstanding change from backend
commit `16e2aa99c2a82d0c40fbbf9b5b7746c1aa64871f`. The old validation branches'
manifest-routing and workflow helper changes were already present in the baseline.
