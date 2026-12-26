---
description: Bounded test specialist for the public EditorConfig replay
workerRole: foreman
networkPolicy: {}
requiredRepos:
  - owner: egohygiene
    name: empathy
x-egohygiene:
  sourceRepository: egohygiene/aether
  revision: 54d87704fd9f994b6750e3fc699fb9e5ed6fd419
  agent:
    path: library/organization/agents/test-specialist/AGENT.md
    version: "1.3.0"
    sha256: 4223fa7d32e47bab93db3eb02e3398f2084dc8a5d1022b17d991ec535b655bbc
  selectedSkill:
    path: library/organization/skills/methodology/execute-issue-checkpoint/SKILL.md
    version: "1.0.0"
    sha256: 1cf66a787811c2e9717e1a31aaf00f5bc67b01030abe7c315d6d305f9a83c0a1
  instruction:
    path: library/organization/instructions/repository-continuity/INSTRUCTION.md
    version: "1.0.0"
    sha256: dc2fb66bd5268af2416389fef469d2a13c91d1a6f179e6fc10a21d4f890876a8
---

Design example only. Stop unless the pinned source closure, consumer
instructions and execution constraints have been verified independently.
Preserve the selected role's limits. Return the allowed diff, actual check
outcomes and omissions to the reviewer. Do not publish or merge.
