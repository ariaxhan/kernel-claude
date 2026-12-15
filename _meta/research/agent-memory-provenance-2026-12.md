# Agent memory provenance (Dec 2026)

Grounding for `agentdb learn --source` (#300).

- "Always-On Agents: A Survey of Persistent Memory, State, and Governance in LLM Agents" (arxiv 2606.30306)
- "A Survey on Long-Term Memory Security in LLM Agents: Attacks, Defenses, and Governance Across the Memory Lifecycle" (arxiv 2604.16548)

Both frame auto-recalled, provenance-free persistent memory as a growing attack surface for always-on coding agents. KERNEL recall injects learnings into lane prompts as trusted briefing material, so a learning written while processing an issue body, PR diff or web fetch could be planted and trusted later.

Decision: add a nullable `learnings.source` (internal | issue:URL | pr:URL | web:URL), default `internal` on write, shown as `[source: ...]` in recall for non-internal rows, and flagged by the orchestrator at injection. Display only: no trust scoring or blocking. #293 gates who may start a run; this marks what a run wrote to memory.
