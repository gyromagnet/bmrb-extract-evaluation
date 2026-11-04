"""Select browser-runner packet manifests before creating a remote session."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


def select_packet_paths(packets: Path, cases: list[str] | None = None) -> list[Path]:
    """Fail closed when no packet manifests or requested cases can be found."""
    if not packets.is_dir():
        msg = f"Packet directory does not exist: {packets}"
        raise ValueError(msg)
    manifests = sorted(packets.glob("*/packet.json"))
    if not manifests:
        msg = f"No case packet.json manifests found under {packets} (expected <root>/<case>/packet.json)"
        raise ValueError(msg)
    if cases:
        requested = set(cases)
        available = {path.parent.name for path in manifests}
        missing = sorted(requested - available)
        if missing:
            msg = f"Requested case(s) not found under {packets}: {', '.join(missing)}"
            raise ValueError(msg)
        manifests = [path for path in manifests if path.parent.name in requested]
    return manifests
