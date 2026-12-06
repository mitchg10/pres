"""Every entity registers a unique name and is documented in the skill catalog."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENTITIES = sorted((ROOT / "gsap-kit" / "entities").glob("*.html"))
CATALOG = (ROOT / ".agents/skills/gsap-kit/entities.md").read_text(encoding="utf-8")


def _registered(path: Path) -> list[str]:
    return re.findall(r"gk\.register\('([\w-]+)'", path.read_text(encoding="utf-8"))


def test_each_entity_registers_its_filename():
    assert ENTITIES
    for path in ENTITIES:
        assert _registered(path) == [path.stem], path.name


def test_each_entity_is_in_catalog():
    for path in ENTITIES:
        assert f"`{path.stem}`" in CATALOG, path.name
