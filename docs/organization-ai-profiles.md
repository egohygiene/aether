# Consumer organization AI profiles

Issue [#77](https://github.com/egohygiene/aether/issues/77) now has a proposed
`aether.organization-ai-profile/v1alpha1` source contract and a usable offline
preview. The consumer owns its profile and context references. Aether supplies
unchanged canonical roles, the owner-generated skill/specification catalog,
existing managed instruction modules and provider adapters.

This checkpoint renders review files from exact checked source inputs. It does
not qualify a release, install skills, fetch context, configure a provider,
authorize an action or satisfy the private released-artifact canary. The full
issue remains open.

## Composition and bindings

```text
Hygiene consumer profile + distribution lock + resolved state
                  ↓ exact external bindings
consumer-owned AI profile + public/consumer-owned context references
                  + explicit canonical role/artifact selections
                  ↓ Aether existing projection adapters
fresh private source-preview packet + exact output inventory
                  ↓ separate reviewed consumer integration
Holon materialization / Realm runtime / Pace adoption
```

The [closed profile schema](../catalog/schemas/aether.organization-ai-profile.v1alpha1.schema.json)
references the existing Hygiene v1 contracts rather than repeating organization
identity, provider ownership, policy selections, inventory or adoption state.
It binds the semantic consumer ID, exact profile/distribution IDs, versions and
canonical JSON hashes, and the exact resolved-state hash. Repository selection
must be a subset of the profile's explicit identities with the selected Aether
capability enabled. The catalog reference remains opaque here; Realm or its
native catalog owner interprets inventory.

The extension stays outside the canonical profile that it hashes. Neither the
Hygiene profile nor its catalog points back to this extension, avoiding a
self-referential hash cycle. Changes require a reviewed new extension version
and refreshed bindings. The profile does not become an ownership ledger.

The adapter executes Hygiene's **declaration validator**, pinned at
`567ec67757feb259a932a8967af75efc7c6ac681`. All four files in
[the owner pin](../catalog/organization-profile-owner.v1alpha1.json) are retained
and verified before execution. Python is compiled from those retained bytes in
an isolated schema tree; caller caches and later schema edits cannot substitute
unchecked code or schemas. This is declaration validation, not authenticated
native adoption or release admission.

Aether selections bind the full declared source revision, exact catalog and
projection-manifest bytes, and explicit agent/artifact versions and normalized
source digests. The existing `AetherValidator.generate_catalog()` computes the
canonical catalog. The caller supplies a relationship-closed artifact set;
the adapter checks owner-declared dependencies and module/agent requirements.
It neither selects defaults nor introduces a second dependency resolver.
Canonical source is retained once, checked and rendered from that snapshot.
An explicit `aether.input_tree_sha256` binds all 500 retained public canonical,
schema and descriptor inputs before any adapter companion verifier executes.
The set includes the current preview schema, never consumer profile instances,
and does not claim those tooling inputs belong to the declared source commit.

The current Hygiene Aether source capability points at
`skill/create-decisions-document`'s distribution manifest. The adapter checks
that exact descriptor, native ID, URI, source revision, version and primary
source digest. **One skill descriptor is not an agent release package.** Other
selected source artifacts remain explicitly bound and independently checked.
The reported commit selector remains declared: the preview does not authenticate
Git commit membership, the complete distribution payload or an immutable release.
Unavailable source declarations stay visible in the owner assessment while
useful checked source previews remain available.

## Context, privacy and authority

Mission, architecture, vocabulary, policy, repository and knowledge inputs are
immutable, credential-free references. The tool never follows those references
or loads their bodies. Synthetic context files demonstrate different consumer
vocabulary without editing any canonical Aether role or skill. Real Ego context
points to an existing public consumer-owned organization document.

Optional runtime slots contain only a logical ID and type. They accept no path,
credential, private body or tool configuration and are not loaded or emitted.
An actual runtime must resolve authorized private context separately. Public
preview validation rejects private/internal profiles and artifact references.
A private preview may retain its private references only in the local mode-0600
packet; it is not a public distribution artifact. No consumer profile or packet
is added to Aether's release build.

Organization action ceilings cover read, plan, write, publish and external
operations. Explicit canonical tool ceilings further bound role tools.
Repository overlays may add context references, deny actions and remove tools;
they cannot add authority fields or widen an organization ceiling. References
are context only and cannot change instruction precedence or current user/tool
authority. The composer never executes a role, skill or command on its behalf.

Claude Code and OpenCode adapters retain their existing explicit tool
allowlists. GitHub/VS Code, Codex-compatible guidance and Zencoder manual import
also carry the narrowed instructions, with `instruction-only` enforcement
reported honestly. Static instructions cannot enforce provider action policy.
Codex's `AGENTS.md` references selected roles; it does not register executable
subagents. A selected specification/skill reference is not an installed tool.

Provider IDs and required capabilities are checked against the actual registry
1.2.0. Missing features fail with `AI-MISSING-PROVIDER-CAPABILITY`; unknown hosts,
including `chatgpt`, fail with `AI-UNSUPPORTED-PROVIDER`. No ChatGPT target or
account capability has been qualified here. The November requirement capture
still needs current official product/account research and a separately supported
host mapping; this source change makes no new product-availability assertion.

## Try the source preview

Use a local Hygiene checkout with the four exact pinned files and the checked-in
public synthetic Organization fixture:

```sh
python3 -m catalog.organization_profile validate \
  --profile tests/fixtures/organization-profile/profile.external.json \
  --consumer tests/fixtures/organization-profile/hygiene/consumer.external.json \
  --distribution tests/fixtures/organization-profile/hygiene/distribution.synthetic.json \
  --state tests/fixtures/organization-profile/hygiene/state.external.json \
  --hygiene-source /path/to/pinned-hygiene \
  --as-of 2026-12-07T00:00:00Z \
  --public-output
```

For review files, replace `validate` with `preview` and append
`--output-directory /path/to/new-review-packet`. Its parent must already exist.
The destination must be fresh and outside source, inputs and owner roots. It is
created mode0700, files mode0600, without overwriting existing output. The tool
writes no consumer tree. A failed write leaves a visible incomplete review
packet; choose a new destination after inspecting the failure.

The sample yields narrowed Claude/OpenCode auditor roles, Claude/Codex repository
guidance and `preview.v1alpha1.json`. The timestamp-free inventory binds profile,
owner source, canonical role/module inputs, exact outputs, explicit provider
limitations and release/private-canary gates. Repeat identical inputs and clock
produce identical bytes. `profile.personal.json` covers a User consumer;
`profile.egohygiene.json` uses the actual eight-capability Ego source candidate.

## Integration, migration and rollback

Aether owns semantics, selected source composition and disposable previews.
Hygiene owns consumer identity, policy, applicability and distribution intent.
Holon owns reviewed new-tree materialization and its existing preserve/conflict/
recovery lifecycle. Realm owns local workspace/host and runtime availability.
Pace owns adoption observation and reviewed reconciliation. The preview does
not add an apply owner, context store, fleet engine or runtime.

For an update, retain the previous profile/hash and packet, select explicit new
source/artifact inputs, refresh Hygiene bindings when necessary, and compare a
fresh packet. `migration.previous_profile_sha256` records the prior selection;
it does not assert that the prior packet is available or approved. Rollback
restores the previously reviewed profile and managed projections through the
existing consumer installer/materializer, preserving local prose, changes and
owner recovery records. No rollback command or automatic deletion is added.

Release qualification under [#38](https://github.com/egohygiene/aether/issues/38),
real host semantic acceptance, #67 default-bundle qualification and #77's private
Incompris canary consuming the same released artifacts remain separate gates.
No private consumer inventory or context was inspected for this checkpoint.
