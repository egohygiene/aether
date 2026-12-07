"""Native source previews and failure boundaries, with exact pinned owner bytes."""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import marshal
import struct
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import yaml

from catalog import organization_profile as ai

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures/organization-profile"
OWNER = FIXTURES / "pinned-hygiene"
AS_OF = "2026-12-07T00:00:00Z"


class OrganizationProfileTests(unittest.TestCase):
    def inputs(self, name="external"):
        distribution = "egohygiene" if name == "egohygiene" else "synthetic"
        return [ai.load(FIXTURES / f"profile.{name}.json"),
                ai.load(FIXTURES / f"hygiene/consumer.{name}.json"),
                ai.load(FIXTURES / f"hygiene/distribution.{distribution}.json"),
                ai.load(FIXTURES / f"hygiene/state.{name}.json")]

    def preview(self, values=None, **kwargs):
        return ai.preview(*(values or self.inputs()), hygiene_source=kwargs.pop("hygiene_source", OWNER),
                          as_of=AS_OF, public_output=kwargs.pop("public_output", True), **kwargs)

    def rejected(self, values, code):
        with self.assertRaisesRegex(ai.ProfileError, "^" + code + "$"):
            self.preview(values)

    def rebind(self, values):
        profile, consumer, distribution, state = values
        consumer["distribution"] = ai.binding(distribution)
        state["profile"] = ai.binding(consumer)
        state["distribution"] = ai.binding(distribution)
        profile["hygiene"] = {"profile": ai.binding(consumer), "distribution": ai.binding(distribution),
                              "state_sha256": ai.digest(state)}

    def test_real_ego_and_external_organization_and_user_render_useful_previews(self):
        for name in ("egohygiene", "external", "personal"):
            with self.subTest(name=name):
                files = self.preview(self.inputs(name))
                self.assertEqual(len(files), 5)
                manifest = json.loads(files["preview.v1alpha1.json"])
                self.assertEqual(manifest["status"], "source-preview")
                self.assertEqual(manifest["source_anchor"]["scope"], "one-skill-descriptor-not-agent-release")
                self.assertEqual(manifest["release_admission"], "not-qualified")
                self.assertFalse(manifest["adoption_authorized"])
                self.assertFalse(manifest["publication_authorized"])
                self.assertIn("PF-SOURCE-PREVIEW", manifest["owner_assessment"]["diagnostics"])
                for output in manifest["outputs"]:
                    self.assertEqual(ai.sha(files[output["path"]]), output["sha256"])
                claude = files["repositories/0/claude-code/.claude/agents/auditor.md"].decode()
                self.assertEqual(yaml.safe_load(claude.split("---\n", 2)[1])["tools"], ["Read", "Glob", "Grep"])
                self.assertIn("Audit", claude)
                self.assertEqual(claude.count(ai.START), 1)
                self.assertEqual(claude.count(ai.END), 1)
                self.assertIn("mission reference:", claude)
                self.assertIn("write=deny", claude)
                self.assertNotIn("Map orbital research", claude)
                codex = files["repositories/0/codex-compatible/AGENTS.md"].decode()
                self.assertIn("AGENTS does not register executable subagents", codex)

    def test_same_inputs_are_byte_identical_and_inventory_binds_profile_source(self):
        files = self.preview()
        self.assertEqual(files, self.preview())
        manifest = json.loads(files["preview.v1alpha1.json"])
        self.assertEqual(manifest["profile"], ai.binding(self.inputs()[0]))
        self.assertEqual(manifest["aether"], self.inputs()[0]["aether"])
        self.assertEqual(manifest["source_revision_authenticity"], "not-verified")
        self.assertTrue(manifest["canonical_sources"]["auditor"]["instruction_modules"])

    def test_repository_override_narrows_but_cannot_grant_authority(self):
        values = self.inputs()
        values[0]["repositories"][0]["deny_actions"].append("read")
        files = self.preview(values)
        claude = files["repositories/0/claude-code/.claude/agents/auditor.md"].decode()
        self.assertEqual(yaml.safe_load(claude.split("---\n", 2)[1])["tools"], [])
        values[0]["repositories"][0]["authority"] = {"publish": True}
        self.rejected(values, "AI-PROFILE-SHAPE")

    def test_provider_registry_features_and_unknown_chatgpt_fail_explicitly(self):
        for request, code in [({"id": "chatgpt", "required_features": []}, "AI-UNSUPPORTED-PROVIDER"),
                              ({"id": "codex-compatible", "required_features": ["tools"]}, "AI-MISSING-PROVIDER-CAPABILITY")]:
            with self.subTest(request=request):
                values = self.inputs();values[0]["providers"] = [request]
                self.rejected(values, code)

    def test_existing_github_shared_and_manual_adapters_remain_supported(self):
        values = self.inputs()
        values[0]["providers"] = [{"id": x, "required_features": []} for x in ["github-copilot", "vscode-copilot", "zencoder"]]
        files = self.preview(values)
        for key in ["github-copilot", "vscode-copilot"]:
            self.assertIn(f"repositories/0/{key}/.github/agents/auditor.agent.md", files)
        manual = json.loads(files["repositories/0/zencoder/agents.json"])
        self.assertEqual(manual["status"], "manual-import")
        self.assertEqual(manual["agents"][0]["canonical_tools"], ["read", "search"])
        self.assertEqual(manual["agents"][0]["organization_profile"], ai.binding(values[0]))

    def test_stale_foreign_and_unknown_repository_bindings_fail(self):
        for mutate, code in [(lambda v: v[0]["hygiene"]["profile"].update(sha256="0"*64), "AI-CONSUMER-BINDING"),
                             (lambda v: v[0].update(consumer_id="foreign.consumer"), "AI-CONSUMER-BINDING"),
                             (lambda v: v[0]["repositories"][0].update(name="foreign/repository"), "AI-REPOSITORY-SELECTION")]:
            values = self.inputs();mutate(values);self.rejected(values, code)

    def test_source_catalog_agent_artifact_and_module_tampering_fail(self):
        for selector, code in [("catalog_sha256", "AI-SOURCE-PIN"), ("projection_manifest_sha256", "AI-SOURCE-PIN")]:
            values = self.inputs();values[0]["aether"][selector] = "0"*64;self.rejected(values, code)
        values = self.inputs();values[0]["aether"]["agents"][0]["sha256"] = "0"*64;self.rejected(values, "AI-AGENT-PIN")
        values = self.inputs();values[0]["aether"]["artifacts"][0]["version"] = "999.0.0";self.rejected(values, "AI-ARTIFACT-PIN")
        original = ai.read
        def changed(path):
            data = original(path)
            return data + b"\nchanged module\n" if str(path).endswith("templates/worker-strategy.AGENTS.md") else data
        with patch.object(ai, "read", side_effect=changed):
            self.rejected(self.inputs(), "AI-SOURCE-INPUT-PIN")

    def test_explicit_selection_must_include_real_owner_dependencies(self):
        values = self.inputs()
        values[0]["aether"]["artifacts"] = [x for x in values[0]["aether"]["artifacts"] if x["id"] != "specification/architecture-document"]
        self.rejected(values, "AI-DEPENDENCY-SELECTION")
        values = self.inputs();values[0]["aether"]["agents"][0]["id"] = "unknown"
        self.rejected(values, "AI-UNKNOWN-AGENT")

    def test_owner_anchor_is_exact_descriptor_and_cannot_become_release(self):
        values = self.inputs();cap = values[2]["capabilities"][-1]
        cap["artifact"]["sha256"] = "0"*64
        for repo in values[3]["repositories"]:
            repo["capabilities"][-1]["artifact_sha256"] = "0"*64
        self.rebind(values);self.rejected(values, "AI-ANCHOR-PIN")
        values = self.inputs();values[2]["lifecycle"] = "released";self.rebind(values)
        self.rejected(values, "AI-OWNER-REJECTED")
        values = self.inputs();values[0]["capability_id"] = "repository-foundation"
        self.rejected(values, "AI-SOURCE-ANCHOR")

    def test_private_reference_is_never_admitted_to_public_projection(self):
        values = self.inputs();values[0]["contexts"][0]["artifact"]["visibility"] = "private"
        self.rejected(values, "AI-PRIVATE-PROJECTION")
        files = self.preview(values, public_output=False)
        self.assertIn("preview.v1alpha1.json", files)
        self.assertNotIn("optional-private-knowledge", b"".join(files.values()).decode())
        # No runtime source/path/body is accepted, even as an extra property.
        values = self.inputs();values[0]["runtime_slots"][0]["path"] = "/secret/context"
        self.rejected(values, "AI-PROFILE-SHAPE")

    def test_credentials_mutable_refs_and_instruction_marker_injection_fail_or_escape(self):
        for uri in ["https://user:secret@example.invalid/v1/context.json", "https://example.invalid/main/context.json"]:
            values = self.inputs();values[0]["contexts"][0]["artifact"]["uri"] = uri
            self.rejected(values, "AI-OWNER-REJECTED")
        values = self.inputs();values[0]["contexts"][0]["artifact"]["uri"] = "https://example.invalid/v1/`<script>"
        files = self.preview(values)
        data = files["repositories/0/claude-code/CLAUDE.md"].decode()
        self.assertNotIn("<script>", data)
        self.assertIn("\\u003cscript\\u003e", data)

    def test_hygiene_snapshot_ignores_poisoned_pyc_and_checks_all_schema_bytes(self):
        with tempfile.TemporaryDirectory() as temporary:
            owner = Path(temporary)/"owner";shutil.copytree(OWNER, owner)
            source = owner/"tools/portable_foundation.py"
            cache = Path(importlib.util.cache_from_source(str(source)));cache.parent.mkdir()
            payload = compile("raise RuntimeError('poisoned-owner-cache')", str(source), "exec")
            header = importlib.util.MAGIC_NUMBER + struct.pack("<III", 0, int(source.stat().st_mtime), len(source.read_bytes()))
            cache.write_bytes(header + marshal.dumps(payload))
            # Prove a normal source loader WOULD execute the timestamp-valid
            # poison. The adapter must instead compile retained checked bytes.
            spec = importlib.util.spec_from_file_location("poisoned_owner_control", source)
            module = importlib.util.module_from_spec(spec)
            with self.assertRaisesRegex(RuntimeError, "poisoned-owner-cache"):
                spec.loader.exec_module(module)
            self.assertEqual(len(self.preview(hygiene_source=owner)), 5)
            p = owner/"schemas/organization-consumer.v1alpha1.schema.json";p.write_bytes(p.read_bytes()+b"\n")
            with self.assertRaisesRegex(ai.ProfileError,"AI-OWNER-PIN"):
                self.preview(hygiene_source=owner)

    def test_owner_reopens_only_verified_snapshot_and_source_remains_unchanged(self):
        with tempfile.TemporaryDirectory() as temporary:
            owner = Path(temporary)/"owner";shutil.copytree(OWNER, owner)
            with ai.owner_validator(owner) as (module, _pin):
                p=owner/"schemas/organization-consumer.v1alpha1.schema.json";p.write_text('{}')
                _,consumer,distribution,state=self.inputs()
                self.assertTrue(module.validate(consumer,distribution,state,as_of=AS_OF,public_output=True)["valid"])

    def test_packet_private_permissions_no_overwrite_or_repo_mutation(self):
        files=self.preview()
        with tempfile.TemporaryDirectory() as temporary:
            destination=Path(temporary)/"packet"
            ai.write_packet(destination,files,protected=[OWNER])
            self.assertEqual(destination.stat().st_mode & 0o777,0o700)
            for path in destination.rglob('*'):
                if path.is_file():self.assertEqual(path.stat().st_mode & 0o777,0o600)
            with self.assertRaisesRegex(ai.ProfileError,"AI-OUTPUT-EXISTS"):
                ai.write_packet(destination,files)
        with self.assertRaisesRegex(ai.ProfileError,"AI-OUTPUT-PROTECTED"):
            ai.write_packet(ROOT/"unowned-preview-test",files)

    def test_cli_diagnostics_do_not_echo_private_rejected_data(self):
        with tempfile.TemporaryDirectory() as temporary:
            path=Path(temporary)/"profile.json";path.write_text('{"secret-marker":"not-valid"}')
            args=[sys.executable,str(ROOT/'catalog/organization_profile.py'),'validate','--profile',str(path),
                  '--consumer',str(FIXTURES/'hygiene/consumer.external.json'),
                  '--distribution',str(FIXTURES/'hygiene/distribution.synthetic.json'),
                  '--state',str(FIXTURES/'hygiene/state.external.json'),'--hygiene-source',str(OWNER),'--as-of',AS_OF]
            result=subprocess.run(args,text=True,capture_output=True)
            self.assertEqual(result.returncode,1)
            self.assertEqual(json.loads(result.stdout),{"valid":False,"diagnostics":["AI-PROFILE-SHAPE"]})
            self.assertEqual(result.stderr,"")
            self.assertNotIn("secret-marker",result.stdout)


if __name__ == '__main__':
    unittest.main()
