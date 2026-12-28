"""What a Shopdesk workspace can have. The one place where this is written down."""

import json
from pathlib import Path

# name -> {"for": what it is for, "needs": [...]}
# An entry in "needs" is a name, or a list of names of which one is enough.
CATALOG = json.loads(Path(__file__).with_name("catalog.json").read_text(encoding="utf-8"))
