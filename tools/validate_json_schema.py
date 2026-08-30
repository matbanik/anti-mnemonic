"""Validate one JSON document against a JSON Schema using argv-only paths."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import jsonschema


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", type=Path)
    parser.add_argument("schema", type=Path)
    args = parser.parse_args()

    try:
        with args.document.open(encoding="utf-8") as document_file:
            instance = json.load(document_file)
        with args.schema.open(encoding="utf-8") as schema_file:
            schema = json.load(schema_file)
        jsonschema.validate(instance, schema)
    except Exception as exc:  # The wrapper maps any validation/read failure uniformly.
        print(str(exc))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
