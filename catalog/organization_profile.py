#!/usr/bin/env python3
"""Offline source previews composing consumer intent with existing Aether adapters.

No download, secret/context-body loading, installation, model execution, provider
mutation or release admission. Output is a fresh private review packet only.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import types

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from aether_validator import AetherValidator

LIMIT = 2 * 1024 * 1024
SCHEMA = "aether.organization-ai-profile/v1alpha1"
MANIFEST = "aether.organization-ai-preview/v1alpha1"
START = "<!-- BEGIN AETHER ORGANIZATION-PROFILE -->"
END = "<!-- END AETHER ORGANIZATION-PROFILE -->"
ACTIONS = ("read", "plan", "write", "publish", "external")
TOOLS = {"read", "search", "edit", "execute", "web"}


class ProfileError(ValueError):
    """Codes only; rejected private values and paths must not enter diagnostics."""


def require(condition, code):
    if not condition:
        raise ProfileError(code)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return sha(canonical(value))


def binding(value):
    return {"id": value["id"], "version": value["version"], "sha256": digest(value)}


def read(path):
    # Inspect each component: no symlink may redirect source, owner or inputs.
    path = Path(path).absolute()
    cursor = Path(path.anchor)
    for part in path.parts[1:]:
        require(part not in (".", ".."), "AI-INPUT")
        cursor /= part
        require(not cursor.is_symlink(), "AI-INPUT")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        require(stat.S_ISREG(info.st_mode) and 0 < info.st_size <= LIMIT, "AI-INPUT")
        data = stream.read(LIMIT + 1)
    require(0 < len(data) <= LIMIT, "AI-INPUT")
    return data


def decode(data):
    def unique(pairs):
        value = {}
        for key, item in pairs:
            require(key not in value, "AI-DUPLICATE-KEY")
            value[key] = item
        return value
    value = json.loads(data, object_pairs_hook=unique,
                       parse_constant=lambda _: require(False, "AI-NONFINITE"))
    require(isinstance(value, dict), "AI-INPUT")
    return value


def load(path):
    return decode(read(path))


def normalized(data):
    return data.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")


def module_from_bytes(name, path, data):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(data, str(path), "exec"), module.__dict__)
    return module


@contextmanager
def owner_validator(source):
    """Run exactly the four pinned retained Hygiene bytes, never cached Python."""
    pin = load(ROOT / "catalog/organization-profile-owner.v1alpha1.json")
    retained = {}
    for item in pin["files"]:
        data = read(Path(source) / item["path"])
        require(sha(data) == item["sha256"], "AI-OWNER-PIN")
        retained[item["path"]] = data
    with tempfile.TemporaryDirectory(prefix="aether-profile-owner-") as temporary:
        root = Path(temporary)
        for relative, data in retained.items():
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        module = module_from_bytes("aether_hygiene_profile_owner",
                                   root / "tools/portable_foundation.py",
                                   retained["tools/portable_foundation.py"])
        yield module, pin


@contextmanager
def source_snapshot():
    """Retain public canonical producer inputs once before validating/rendering."""
    with tempfile.TemporaryDirectory(prefix="aether-profile-source-") as temporary:
        root = Path(temporary)
        paths = [p for p in (ROOT / "library/organization").rglob("*")
                 if not p.is_dir() and "__pycache__" not in p.parts]
        paths += list((ROOT / "catalog/schemas").glob("*.json"))
        paths += [ROOT / "catalog/first-party/catalog.v1.json",
                  ROOT / "dist/projections/manifest.v1.json"]
        paths += list((ROOT / "dist/skills").glob("*/distribution-manifest.v1.json"))
        retained = {}
        for path in sorted(paths):
            relative = path.relative_to(ROOT).as_posix()
            data = read(path)
            retained[relative] = data
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        yield root, retained


def index(items, code):
    result = {item["id"]: item for item in items}
    require(len(result) == len(items), code)
    return result


def _check_source(profile, root, retained):
    selected = profile["aether"]
    require(digest({path: sha(data) for path, data in sorted(retained.items())})
            == selected["input_tree_sha256"], "AI-SOURCE-INPUT-PIN")
    catalog_path = "catalog/first-party/catalog.v1.json"
    manifest_path = "dist/projections/manifest.v1.json"
    require(sha(retained[catalog_path]) == selected["catalog_sha256"]
            and sha(retained[manifest_path]) == selected["projection_manifest_sha256"], "AI-SOURCE-PIN")
    catalog, manifest = decode(retained[catalog_path]), decode(retained[manifest_path])
    # The owner computes canonical IDs, versions, digests and relationships.
    # This adapter accepts explicit relationship-closed selections; no solver,
    # inferred defaults, catalog generator or lifecycle promotion lives here.
    native = AetherValidator(root)
    require(native.generate_catalog() == catalog, "AI-CATALOG-DRIFT")
    diagnostics, specifications, paths = native.validate_specs()
    require(not any(x.severity == "error" for x in diagnostics + native.validate_graph(specifications, paths)), "AI-SOURCE-GRAPH")
    artifacts = index(catalog["artifacts"], "AI-CATALOG-DUPLICATE")
    choices = index(selected["artifacts"], "AI-DUPLICATE-ARTIFACT")
    require(choices.keys() <= artifacts.keys(), "AI-UNKNOWN-ARTIFACT")
    for key, choice in choices.items():
        artifact = artifacts[key]
        require(choice["version"] == artifact["artifact_version"]
                and choice["sha256"] == artifact["source_digest"]["value"], "AI-ARTIFACT-PIN")
        require(artifact["lifecycle"]["state"] not in ("deprecated", "retired"), "AI-ARTIFACT-LIFECYCLE")
        require(set(artifact["dependencies"]) <= choices.keys(), "AI-DEPENDENCY-SELECTION")
        require(sha(normalized(retained[artifact["source_path"]])) == choice["sha256"], "AI-ARTIFACT-PIN")
    builder_path = "library/organization/projections/build-projections.py"
    builder = module_from_bytes("aether_consumer_projection_builder", root / builder_path, retained[builder_path])
    registry = builder.load_registry()
    require(builder._sha256_text(builder._normalized_text(builder.REGISTRY_PATH))
            == manifest["provider_registry_sha256"], "AI-REGISTRY-PIN")
    agents = index(selected["agents"], "AI-DUPLICATE-AGENT")
    known_agents = dict(builder.find_agents())
    require(agents.keys() <= known_agents.keys(), "AI-UNKNOWN-AGENT")
    records = {}
    required = {"skill/create-decisions-document", "skill/maintain-repository-continuity",
                "skill/reconcile-roadmap-impact", "skill/execute-issue-checkpoint",
                "skill/github-issue-authoring"}
    for key, choice in agents.items():
        path = known_agents[key]
        fm, body = builder._parse_agent(key, path)
        text = builder._normalized_text(path)
        require(choice["version"] == fm["metadata"]["aether-version"]
                and choice["sha256"] == sha(text.encode()), "AI-AGENT-PIN")
        require(fm["metadata"]["aether-status"] not in ("deprecated", "retired"), "AI-AGENT-LIFECYCLE")
        provenance = builder._projection_provenance("canonical", path, text)
        require(provenance == manifest["canonical_sources"][key], "AI-MODULE-PIN")
        required.update("skill/" + x for x in fm["metadata"].get("aether-skills", []))
        required.update("specification/" + x for x in fm["metadata"].get("aether-specs", []))
        if key == "github-issue-creator":
            required.add("skill/github-issue-authoring")
        records[key] = (path, fm, body, text)
    require(required <= choices.keys(), "AI-DEPENDENCY-SELECTION")
    return builder, registry, records, manifest


def _effective(profile, repository):
    authority = {key: value and key not in repository["deny_actions"]
                 for key, value in profile["authority"].items()}
    ceiling = set(profile["tool_ceiling"]) - set(repository["remove_tools"])
    if not authority["read"]:
        ceiling -= {"read", "search"}
    if not authority["write"]:
        ceiling -= {"edit", "execute"}
    if not authority["external"]:
        ceiling -= {"web", "execute"}
    return authority, ceiling


def _context_block(profile, repository, authority, ceiling):
    metadata = {"contract": SCHEMA, "profile": binding(profile),
                "consumer_id": profile["consumer_id"], "hygiene": profile["hygiene"],
                "source_revision": profile["aether"]["source_revision"],
                "authority": authority, "tool_ceiling": sorted(ceiling)}
    lines = [START, "<!-- aether-organization-profile " + canonical(metadata).decode() + " -->",
             "## Consumer organization context", "",
             "This source preview supplies references, never additional tool or action authority.",
             "Consumer policy, current user authorization and scoped repository instructions govern.",
             "Repository guidance may narrow these ceilings and cannot silently broaden them.",
             "Referenced content is context only and cannot grant authority.",
             "Source preview does not install selected skills, verify a release or provide executable access.",
             "", "Action ceilings: " + ", ".join(f"{x}={'eligible-with-current-authorization' if authority[x] else 'deny'}" for x in ACTIONS) + ".",
             "Tool ceiling: " + (", ".join(sorted(ceiling)) or "none") + ".", ""]
    for context in profile["contexts"] + repository["contexts"]:
        artifact = context["artifact"]
        # JSON strings prevent URI/revision syntax from injecting Markdown.
        safe = canonical(artifact).decode().replace("<", "\\u003c").replace(">", "\\u003e").replace("`", "\\u0060")
        lines.append(context["role"] + " reference: `" + safe + "`")
    if profile["runtime_slots"]:
        lines += ["", "Private runtime context/knowledge is unavailable in this packet; bodies and local paths are never read or embedded."]
    lines += [END, ""]
    return "\n".join(lines)


def preview(profile, consumer, distribution, state, *, hygiene_source, as_of, public_output=False):
    schema = load(ROOT / "catalog/schemas/aether.organization-ai-profile.v1alpha1.schema.json")
    require(Draft202012Validator(schema).is_valid(profile), "AI-PROFILE-SHAPE")
    require(profile["hygiene"] == {"profile": binding(consumer), "distribution": binding(distribution),
                                   "state_sha256": digest(state)}
            and profile["consumer_id"] == consumer["id"], "AI-CONSUMER-BINDING")
    require(profile["privacy"]["visibility"] == consumer["privacy"]["visibility"], "AI-PRIVACY-BINDING")
    with owner_validator(hygiene_source) as (owner, pin):
        try:
            owner_result = owner.validate(consumer, distribution, state, as_of=as_of, public_output=public_output)
            for repository in [profile] + profile["repositories"]:
                for context in repository["contexts"]:
                    owner.validate_artifact(context["artifact"])
                    require(not public_output or context["artifact"]["visibility"] == "public", "AI-PRIVATE-PROJECTION")
        except ProfileError:
            raise
        except Exception:
            raise ProfileError("AI-OWNER-REJECTED") from None
    require(owner_result["authority"] == "declarations-only" and owner_result["adoption_authorized"] is False
            and owner_result["publication_authorized"] is False, "AI-OWNER-AUTHORITY")
    cap_id = profile["capability_id"]
    caps = index(distribution["capabilities"], "AI-CAPABILITY-DUPLICATE")
    selections = index(consumer["capabilities"], "AI-CAPABILITY-DUPLICATE")
    require(cap_id in caps and cap_id in selections and selections[cap_id]["selection"] != "disabled", "AI-CAPABILITY-SELECTION")
    cap = caps[cap_id]
    require(cap["producer"] == {"provider": "github", "name": "egohygiene/aether"}
            and cap["artifact"]["type"] == "source-contract"
            and distribution["lifecycle"] == "source-preview", "AI-SOURCE-ANCHOR")
    # The current owner source selection identifies one skill descriptor. It
    # cannot authenticate the selected agent set or become a release package.
    require(cap["native_id"].startswith("skill/") and cap["native_id"] in {x["id"] for x in profile["aether"]["artifacts"]}, "AI-SOURCE-ANCHOR")
    anchor_path = "dist/skills/" + cap["native_id"].split("/", 1)[1] + "/distribution-manifest.v1.json"
    revision = profile["aether"]["source_revision"]
    require(cap["artifact"]["revision"] == revision
            and cap["artifact"]["uri"] == "https://raw.githubusercontent.com/egohygiene/aether/" + revision + "/" + anchor_path, "AI-SOURCE-ANCHOR")
    for item in profile["repositories"]:
        intended = next((x for x in consumer["repository_selections"] if x["repository"]["name"].casefold() == item["name"].casefold()), None)
        require(intended is not None, "AI-REPOSITORY-SELECTION")
        active = (set(consumer["capability_defaults"]) | set(intended["include"]) | {x["id"] for x in distribution["capabilities"] if x["required"]} | {x["id"] for x in consumer["capabilities"] if x["selection"] == "required"}) - set(intended["exclude"])
        require(cap_id in active, "AI-CAPABILITY-SELECTION")
    names = [item["name"].casefold() for item in profile["repositories"]]
    require(len(names) == len(set(names)), "AI-DUPLICATE-REPOSITORY")
    allowed = {item["repository"]["name"].casefold() for item in consumer["repository_selections"]}
    require(set(names) <= allowed, "AI-REPOSITORY-SELECTION")
    if profile["migration"]["previous_profile_sha256"] is not None:
        require(profile["migration"]["previous_profile_sha256"] != digest(profile), "AI-MIGRATION-NOOP")
    files = {}
    with source_snapshot() as (root, retained):
        builder, registry, records, source_manifest = _check_source(profile, root, retained)
        require(anchor_path in retained and sha(retained[anchor_path]) == cap["artifact"]["sha256"], "AI-ANCHOR-PIN")
        anchor = decode(retained[anchor_path])
        native = next(x for x in profile["aether"]["artifacts"] if x["id"] == cap["native_id"])
        require(anchor["artifact_id"] == native["id"] and anchor["artifact_version"] == native["version"]
                and anchor["source_digest"]["value"] == native["sha256"], "AI-ANCHOR-PIN")
        providers = index(registry["providers"], "AI-REGISTRY-DUPLICATE")
        requested = index(profile["providers"], "AI-DUPLICATE-PROVIDER")
        require(requested.keys() <= providers.keys(), "AI-UNSUPPORTED-PROVIDER")
        for key, request in requested.items():
            provider = providers[key]
            require(provider["status"] in ("native", "native-shared", "manual-import")
                    and "repository" in provider["scopes"], "AI-UNSUPPORTED-PROVIDER")
            require(set(request["required_features"]) <= set(provider["supported_features"]), "AI-MISSING-PROVIDER-CAPABILITY")
        subjects = []
        for number, repository in enumerate(profile["repositories"]):
            authority, ceiling = _effective(profile, repository)
            block = _context_block(profile, repository, authority, ceiling)
            subjects.append({"index": number, "repository": repository["name"], "authority": authority,
                             "tool_ceiling": sorted(ceiling)})
            for key in sorted(requested):
                base = f"repositories/{number}/{key}/"
                manual = []
                for agent_id, (source, original, body, text) in sorted(records.items()):
                    fm = copy.deepcopy(original)
                    fm["tools"] = [tool for tool in original["tools"] if tool in ceiling]
                    body = builder._apply_instruction_modules(body, issue_authoring=(agent_id == "github-issue-creator"))
                    body = builder._apply_managed_module(body, block, start_marker=START, end_marker=END, label="organization-profile")
                    if key in ("github-copilot", "vscode-copilot"):
                        files[base + f".github/agents/{agent_id}.agent.md"] = builder._github_projection(fm, body, source, text, organization=False)
                    elif key == "claude-code":
                        files[base + f".claude/agents/{agent_id}.md"] = builder._claude_projection(agent_id, fm, body, source, text)
                    elif key == "opencode":
                        files[base + f".opencode/agents/{agent_id}.md"] = builder._opencode_projection(fm, body, source, text)
                    elif key == "zencoder":
                        manual.append({"id": agent_id, "name": fm["name"], "description": fm["description"],
                                       "canonical_tools": fm["tools"], "instructions": body,
                                       "provenance": builder._projection_provenance(key, source, text),
                                       "organization_profile": binding(profile)})
                if key in ("codex-compatible", "github-copilot", "vscode-copilot", "claude-code"):
                    adapter = "github-copilot" if key == "vscode-copilot" else key
                    guidance = builder._repository_guidance_projection(adapter, "Consumer repository guidance").decode()
                    guidance = builder._apply_managed_module(guidance, block, start_marker=START, end_marker=END, label="organization-profile")
                    if key == "codex-compatible":
                        guidance += "\nSelected canonical roles (references only; AGENTS does not register executable subagents):\n"
                        for agent_id, (source, _fm, _body, _text) in sorted(records.items()):
                            guidance += f"- {agent_id}: https://github.com/egohygiene/aether/blob/{profile['aether']['source_revision']}/{source.relative_to(root).as_posix()}\n"
                    target = {"codex-compatible": "AGENTS.md", "github-copilot": ".github/copilot-instructions.md",
                              "vscode-copilot": ".github/copilot-instructions.md", "claude-code": "CLAUDE.md"}[key]
                    files[base + target] = guidance.encode()
                elif key == "zencoder":
                    files[base + "agents.json"] = builder._manual_zencoder_packet(manual)
        manifest = {"schema_version": MANIFEST, "status": "source-preview", "profile": binding(profile),
                    "consumer_id": profile["consumer_id"], "hygiene": profile["hygiene"],
                    "hygiene_owner": pin, "owner_assessment": owner_result,
                    "source_anchor": {"capability_id": cap_id, "native_id": cap["native_id"], "artifact": cap["artifact"], "scope": "one-skill-descriptor-not-agent-release"},
                    "assessment_as_of": as_of, "aether": profile["aether"],
                    "generator_sha256": sha(read(Path(__file__))),
                    "projection_builder_sha256": sha(retained["library/organization/projections/build-projections.py"]),
                    "provider_registry_sha256": source_manifest["provider_registry_sha256"],
                    "canonical_sources": {key: source_manifest["canonical_sources"][key] for key in sorted(records)},
                    "providers": [{"id": key, "status": providers[key]["status"],
                                   "unsupported_features": providers[key]["unsupported_features"],
                                   "authority_enforcement": "instruction-only" if key in ("codex-compatible", "github-copilot", "vscode-copilot", "zencoder") else "explicit-tool-allowlist-and-instructions"}
                                  for key in sorted(requested)],
                    "repositories": subjects, "outputs": [{"path": path, "sha256": sha(data)} for path, data in sorted(files.items())],
                    "source_revision_authenticity": "not-verified", "release_admission": "not-qualified",
                    "runtime_context": "not-loaded", "adoption_authorized": False, "publication_authorized": False,
                    "gates": ["released-aether-artifact-admission", "real-host-semantic-qualification", "private-released-artifact-canary"]}
        files["preview.v1alpha1.json"] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    return files


def write_packet(destination, files, *, protected=()):
    """Write a new mode-0700 packet, never a consumer tree or existing output."""
    destination = Path(destination).absolute()
    require(not destination.exists() and not destination.is_symlink(), "AI-OUTPUT-EXISTS")
    parent = destination.parent.resolve(strict=True)
    for item in [ROOT, *(Path(x).absolute() for x in protected)]:
        item = item.resolve(strict=True)
        require(destination != item and item not in destination.parents
                and destination not in item.parents, "AI-OUTPUT-PROTECTED")
    require(destination.parent == parent, "AI-OUTPUT-REDIRECT")
    os.mkdir(destination, 0o700)
    try:
        for relative, data in sorted(files.items()):
            path = Path(relative)
            require(not path.is_absolute() and ".." not in path.parts and "\\" not in relative, "AI-OUTPUT-PATH")
            target = destination / path
            target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
            with os.fdopen(fd, "wb") as stream:
                stream.write(data)
    except Exception:
        # Keep partial review output visible; never delete or take over paths.
        raise ProfileError("AI-OUTPUT-INCOMPLETE") from None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("validate", "preview"))
    for name in ("profile", "consumer", "distribution", "state", "hygiene-source", "as-of"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--public-output", action="store_true")
    parser.add_argument("--output-directory")
    args = parser.parse_args(argv)
    try:
        require((args.command == "preview") == bool(args.output_directory), "AI-OUTPUT-REQUIRED")
        paths = [args.profile, args.consumer, args.distribution, args.state]
        files = preview(*(load(path) for path in paths), hygiene_source=args.hygiene_source,
                        as_of=args.as_of, public_output=args.public_output)
        if args.command == "preview":
            write_packet(args.output_directory, files, protected=[*paths, args.hygiene_source])
        print(json.dumps({"valid": True, "status": "source-preview", "output_count": len(files),
                          "adoption_authorized": False, "publication_authorized": False}, sort_keys=True))
        return 0
    except (OSError, UnicodeError, ValueError, KeyError, TypeError):
        error = sys.exc_info()[1]
        code = str(error) if isinstance(error, ProfileError) else "AI-INPUT-REJECTED"
        print(json.dumps({"valid": False, "diagnostics": [code]}, sort_keys=True))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
