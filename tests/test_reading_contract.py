from __future__ import annotations

import json
import unittest
from pathlib import Path

from vet_knowledge.io import read_json
from vet_knowledge.schemas import Catalog, SchemaStore

REPO = Path(__file__).resolve().parents[1]


class ReadingContractTests(unittest.TestCase):
    def test_budgets_are_valid_and_meet_the_accepted_scale(self) -> None:
        store = SchemaStore(fixture_root=REPO)
        budget = read_json(REPO, "tests/scale/budget.json")
        self.assertEqual(store.errors("tests/contracts/scale-budget.schema.json", budget, "."), [])
        assert isinstance(budget, dict)
        metadata, media = budget["metadata"], budget["media"]
        assert isinstance(metadata, dict) and isinstance(media, dict)
        self.assertGreaterEqual(int(str(metadata["minimumEntities"])), 50_000)
        self.assertGreaterEqual(int(str(metadata["minimumJsonBytes"])), 500 * 1024**2)
        self.assertGreaterEqual(int(str(media["minimumBytes"])), 1024**3)
        self.assertGreaterEqual(int(str(media["minimumSmallFiles"])), 2000)
        self.assertEqual(budget["maxRssMiB"], 1536)
        self.assertEqual(budget["duckdbMemoryMiB"], 512)

    def test_every_profile_has_an_explicit_envelope_and_domain_projection(self) -> None:
        store = SchemaStore(fixture_root=REPO)
        value = read_json(REPO, "tests/reading/types.json")
        self.assertEqual(store.errors("tests/contracts/reading-types.schema.json", value, "."), [])
        assert isinstance(value, dict) and isinstance(value["profiles"], dict)
        self.assertEqual(set(value["profiles"]), set(Catalog(store).bindings))
        for profile, projection in value["profiles"].items():
            assert isinstance(projection, dict)
            self.assertEqual(
                set(projection),
                {
                    "id",
                    "profile",
                    "schemaVersion",
                    "data",
                    "localizedContent",
                    "sources",
                    "identifiers",
                    "editorial",
                },
                profile,
            )
            self.assertIsInstance(projection["data"], dict)
            self.assertNotIn('"ANY"', json.dumps(projection))
