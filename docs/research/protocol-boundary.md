# One evidence reference over two optional protocols

[Research #138](https://github.com/egohygiene/aether/issues/138) · 2026-12-26

**Keep both transports optional.** Use the existing local evidence importer
today. A consumer with a reviewed need could use MCP for invoking a tool and
Open Responses for model I/O. Neither endpoint can declare a packet admissible.

## Version receipt

- The dated [MCP introduction](https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro)
  resolves. The [latest specification](https://modelcontextprotocol.io/specification/latest)
  selected **2026-07-28** at review. Pin the [basic protocol](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/aa5ff743903c20d5e6af50f16eeb0418705ea063/docs/specification/2026-07-28/basic/index.mdx).
  This revision is stateless and carries protocol and client metadata per
  request. A connection cannot establish the user's session or consent.
  The [license transition](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/aa5ff743903c20d5e6af50f16eeb0418705ea063/LICENSE)
  distinguishes new Apache-2.0 contributions, remaining MIT work and
  CC-BY-4.0 documentation. Verify the specific files before reuse.
- [FastMCP](https://gofastmcp.com/getting-started/welcome) is an optional
  implementation. The [4.2.11 source](https://github.com/PrefectHQ/fastmcp/tree/4e9c1b931723bc9809c182c3fdc23944cbef2c0a)
  requires Python 3.11+. The full package selects slim client and server extras.
  The [slim manifest](https://github.com/PrefectHQ/fastmcp/blob/4e9c1b931723bc9809c182c3fdc23944cbef2c0a/fastmcp_slim/pyproject.toml)
  constrains MCP to 2.3 or later below 3, with mcp-types 2.x. The
  [source lock](https://github.com/PrefectHQ/fastmcp/blob/4e9c1b931723bc9809c182c3fdc23944cbef2c0a/uv.lock)
  resolves both to 2.3.0. This is a research pin, independent of Aether's
  requirements. Apache-2.0 applies to FastMCP. Verify transitive licenses,
  supported protocol versions and transport behavior before enabling either
  extra. No server or SDK was installed or live-qualified.
- The [Open Responses specification](https://www.openresponses.org/specification)
  selected **2026-04-24**. The [changelog](https://github.com/openresponses/openresponses/blob/dce9ddb91921427c2ba06901c7dfaf0cc7056799/CHANGELOG.md)
  records WebSocket turns alongside HTTP streaming. Pin the
  [OpenAPI document](https://www.openresponses.org/openapi/2026-04-24/openapi.json).
  The project uses Apache-2.0. Provider terms, storage and model costs are
  separate choices. No remote provider is selected.

## Offline trace

The [fixture](../../catalog/evidence-packets/fixtures/transport-exchange.json)
shows a synthetic request and a deliberately abbreviated response. The
[packet importer](../../catalog/evidence-packets/README.md) validates actual
artifact bytes and destination authority separately. The protocol examples
exercise the boundary without claiming wire conformance.

1. Resolve the pinned public packet by ID **and digest**. Require the explicit
   destination, external policy admission, current session capability and
   consent for the purpose. An MCP read-only hint alone grants nothing.
2. The host permits only `read_public_packet_ref` with that ID. Match JSON-RPC
   request 7 to result 7. Return the identifier only. Check result shape,
   `isError`, and any fresh input request before proceeding. Do not log
   arguments, credentials, tool output or private memory.
3. Separately authorize any model destination. The example uses an unbound
   model, no tools and `store: false`. A returned assistant message can cite
   the reference. It cannot vouch for a source or trigger an action. A
   response ID or previous conversation must never restore permissions.
   A storage preference alone cannot guarantee provider deletion.
4. Map adapters to `mcp`, `provider` or `filesystem` projections using the
   same packet reference, sensitivity ceiling and policy. Preserve exact
   source spans in the packet. Recheck admission after each boundary. Any
   generated interpretation is separate untrusted content.

| Event | Consumer handling |
| --- | --- |
| Missing consent, revoked session or wider destination | Deny before dispatch and recheck before return. Never try a second provider |
| Transport, authorization or malformed JSON-RPC error | Preserve a typed transport or policy failure. Suppress raw body |
| Tool result has `isError` or requests more input | Record a tool failure or pause for separate authorization. No successful evidence inferred |
| Model failed, incomplete or stream interrupted | Keep terminal status and safe reason. No partial output becomes a confirmed claim |
| Cancellation | For MCP [close the Streamable HTTP response stream or send a stdio cancellation with the request ID](https://modelcontextprotocol.io/specification/2026-07-28/basic/patterns/cancellation). Stop model consumption separately. Record upstream cancellation only if acknowledged. Ignore late output |

MCP authorization for protected HTTP resources and provider authentication
are distinct. Never forward one token to the other. If interoperation is ever
selected, require pinned SDK tests for protocol mismatch, unsupported transports,
empty or invalid result types, denied destinations and reconnect races.
Relay or a consumer runtime owns execution. Aether owns the portable evidence
ceiling. [ADR-0008](../decisions/ADR-0008-portable-review-evidence-and-human-authority.md)
remains proposed. No routing, policy or architecture is adopted here.

Run `python3 -m unittest discover -s tests -p test_cross_agent_evidence.py`.
The offline test checks reference continuity, projection integrity, revocation
and digest mismatch. With no authorized transport, the explicit filesystem
import remains available subject to the same admission checks.
