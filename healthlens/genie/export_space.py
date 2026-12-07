"""Write the Genie Agent definition to genie/healthlens.geniespace.json.

The bundle (resources/genie.yml) deploys this file. Edit genie/space_config.py,
run this script, and commit the regenerated JSON so changes are reviewable.
Ids are deterministic, so the file only changes when the content changes.

Usage (from the healthlens folder):
    uv run python -m genie.export_space
"""

import json
from pathlib import Path

from genie.space_config import build_serialized_space

OUT = Path(__file__).parent / "healthlens.geniespace.json"


def main() -> None:
    space = json.loads(build_serialized_space())
    OUT.write_text(json.dumps(space, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
