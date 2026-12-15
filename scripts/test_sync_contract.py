# Copyright (c) 2026 lingohub GmbH and/or its affiliates.
# SPDX-License-Identifier: Apache-2.0
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

OFFICIAL = "https://github.com/lingohub/lh-backend.git"
SNAPSHOT = "src/main/resources/api-v2-documentation/openapi.json"
LEGACY_SNAPSHOT = "src/integrationTest/resources/openapi/v2.json"


class ContractSyncTest(unittest.TestCase):
    def test_origin_identity_is_checked_before_replacing_contract(self):
        for origin, expected in [("https://github.com/elsewhere/backend.git", False),
                                 (OFFICIAL, True),
                                 ("git@github.com:lingohub/lh-backend.git", True)]:
            with self.subTest(origin=origin):
                self.assert_sync(origin, SNAPSHOT, expected)

    def test_revisions_before_the_snapshot_move_sync_from_the_legacy_path(self):
        self.assert_sync(OFFICIAL, LEGACY_SNAPSHOT, True)

    def test_revision_without_a_snapshot_is_rejected(self):
        self.assert_sync(OFFICIAL, "src/main/resources/elsewhere.json", False)

    def test_operations_the_cli_cannot_send_or_read_are_not_listed_as_supported(self):
        def upload(file):
            return {"requestBody": {"content": {"multipart/form-data": {"schema": {"properties": {"file": file}}}}},
                    "responses": {"202": {}}}
        binary = {"type": "string", "format": "binary"}
        spec = {"paths": {
            "/v2/things/{thingId}/content": {"get": {"operationId": "getThingContent",
                                                     "responses": {"302": {}, "404": {}}}},
            "/v2/things/{thingId}": {"get": {"operationId": "getThing", "responses": {"200": {}}}},
            "/v2/things": {"post": {"operationId": "createThing", **upload(binary)}},
            "/v2/batches": {"post": {"operationId": "createBatch", **upload({"type": "array", "items": binary})}},
            # A form behind a nested reference, and a file array offered next to a JSON body.
            "/v2/bundles": {"post": {"operationId": "createBundle", "responses": {"202": {}}, "requestBody": {"content": {
                "multipart/form-data": {"schema": {"$ref": "#/components/schemas/Envelope/properties/upload"}}}}}},
            "/v2/mixed": {"post": {"operationId": "createMixed", "responses": {"201": {}}, "requestBody": {"content": {
                "application/json": {"schema": {"type": "object"}},
                "multipart/form-data": {"schema": {"properties": {"file": {"type": "array", "items": binary}}}}}}}},
        }, "components": {"schemas": {"Envelope": {"properties": {"upload": {
            "properties": {"file": {"$ref": "#/components/schemas/Files"}}}}},
            "Files": {"type": "array", "items": binary}}}}
        inventory = self.assert_sync(OFFICIAL, SNAPSHOT, True, spec)
        self.assertIn("| `getThingContent` | `GET /v2/things/{thingId}/content` | Pending redirect download |", inventory)
        self.assertIn("| `getThing` | `GET /v2/things/{thingId}` | JSON operation call |", inventory)
        self.assertIn("| `createThing` | `POST /v2/things` | Multipart operation upload |", inventory)
        self.assertIn("| `createBatch` | `POST /v2/batches` | Pending multi-file upload |", inventory)
        self.assertIn("| `createBundle` | `POST /v2/bundles` | Pending multi-file upload |", inventory)
        self.assertIn("| `createMixed` | `POST /v2/mixed` | JSON operation call |", inventory)

    def assert_sync(self, origin, snapshot, expected, spec=None):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            backend = root / "backend"
            backend.mkdir()
            def git(*args):
                return subprocess.run(["git", *args], cwd=backend, check=True, capture_output=True)
            git("init")
            git("remote", "add", "origin", origin)
            source = backend / snapshot
            source.parent.mkdir(parents=True)
            source.write_text(json.dumps(spec or {"paths": {}}))
            git("add", ".")
            git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-m", "Fixture")
            cli = root / "cli"
            for folder in ["scripts", "contract", "docs"]:
                (cli / folder).mkdir(parents=True)
            script = cli / "scripts/sync-contract.py"
            shutil.copyfile(Path(__file__).with_name("sync-contract.py"), script)
            contract = cli / "contract/v2.json"
            contract.write_text("unchanged")
            committed = source.read_text()
            if expected:
                # A clean status can hide local bytes; provenance must use the Git blob.
                git("update-index", "--assume-unchanged", snapshot)
                source.write_text('{"paths":{"/uncommitted":{}}}')
            result = subprocess.run([sys.executable, str(script), str(backend)], capture_output=True, text=True)
            self.assertEqual(result.returncode == 0, expected, result.stderr)
            self.assertEqual(contract.read_text(), committed if expected else "unchanged")
            if expected:
                provenance = json.loads((cli / "contract/provenance.json").read_text())
                self.assertEqual(provenance["path"], snapshot)
                return (cli / "docs/operations.md").read_text()
