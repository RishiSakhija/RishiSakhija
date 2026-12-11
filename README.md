<p align="center">
  <img src="./assets/hero-banner.svg" alt="Rishi Sakhija — Control Plane" width="100%" />
</p>

<p align="center">
  <a href="https://rishisakhija.github.io"><img src="https://img.shields.io/badge/Portfolio-rishisakhija.github.io-00F0FF?style=for-the-badge&logo=githubpages&logoColor=0D1117" alt="Portfolio" /></a>
  <a href="https://linkedin.com/in/rishisakhija"><img src="https://img.shields.io/badge/LinkedIn-rishisakhija-0A66C2?style=for-the-badge&logo=linkedin&logoColor=FFFFFF" alt="LinkedIn" /></a>
  <a href="mailto:rishisakhija7@gmail.com"><img src="https://img.shields.io/badge/Email-rishisakhija7@gmail.com-00FF9C?style=for-the-badge&logo=mail.ru&logoColor=0D1117" alt="Email" /></a>
</p>

---

## `> whoami --config`

```yaml
agent_architect:
  name: "Rishi Sakhija"
  role: "AI/ML Builder — Autonomous Agents, Hybrid Search & $0 Automation"
  education: "Diploma in Computer Engineering @ Government Polytechnic Gandhinagar (CPI: 8.78)"
  engineering_principles:
    - "Build from first principles in Python without heavy agent frameworks"
    - "Route across multiple LLM providers with automatic fallback resilience"
    - "Enforce strict guardrails: <4k char trims, SHA-256 dedup, daily caps & human approval"
    - "Run end-to-end autonomous workflows at $0 infrastructure cost"
```

---

## `> orchestrator.status`

<p align="center">
  <img src="./assets/agent-orchestration.svg" alt="Agent Orchestration — Language Distribution" width="100%" />
</p>

**Multi-Agent Pipeline** · `Planner → Retriever → Executor → Critic → Memory`  
**Provider Routing** · `OpenAI ↔ Anthropic ↔ Groq ↔ Local (Ollama)` with circuit-breaker fallbacks  
**Guardrails** · `Token budgets · Output schemas · PII redaction · Human-in-the-loop gates`  
**Observability** · `Structured JSON logs · Span traces · Cost counters · Drift alerts`

---

## `> projects.index`

### `rishi-os` — Autonomous Agent Runtime
<p align="center">
  <img src="./assets/card-rishi-os.svg" alt="rishi-os — Autonomous Agent Runtime" width="100%" />
</p>

**Pure-Python orchestration kernel** — no LangChain, no AutoGen, no crewAI.  
- **Planner**: LLM-driven task decomposition with dependency graph validation  
- **Retriever**: Hybrid search (BM25 + dense embeddings) with recursive reranking  
- **Executor**: Sandboxed tool calls (Python REPL, HTTP, shell) with timeout & resource limits  
- **Critic**: Self-consistency voting + semantic equivalence checks before commit  
- **Memory**: Append-only event log (JSONL) + vector index (FAISS) + SQLite KV store  
- **Policy Engine**: OPA/Rego rules for allow/deny, cost caps, data egress controls  

```python
# Minimal agent loop — zero framework deps
async def run_agent(goal: str, ctx: Context) -> Result:
    plan = await planner.decompose(goal, ctx)
    for step in plan.steps:
        evidence = await retriever.fetch(step.query, ctx)
        output = await executor.run(step.tool, step.args, evidence)
        verdict = await critic.evaluate(step, output, ctx)
        if not verdict.passed:
            return Result.failed(verdict.reason)
        ctx.memory.append(output)
    return Result.success(ctx.memory)
```

🔗 **Repo**: `github.com/RishiSakhija/rishi-os` · **Status**: `v0.2-alpha` · **License**: `MIT`

---

### `tech-intel` — Automated Dependency & Vulnerability Intelligence
<p align="center">
  <img src="./assets/card-tech-intel.svg" alt="tech-intel — Security Intelligence Dashboard" width="100%" />
</p>

**Zero-cost security posture** across all repositories — runs on GitHub Actions free tier.  
- **OSV + GitHub Advisory** ingestion with CVE enrichment (CVSS, EPSS, exploit availability)  
- **Dependabot-class PR automation**: grouped updates, semantic version filtering, auto-merge on green CI  
- **License compliance**: SPDX scanning, copyleft flagging, SBOM generation (CycloneDX/SPDX)  
- **Supply chain**: Sigstore keyless signing, SLSA provenance, artifact attestations  
- **Dashboard**: Per-repo health score, trend sparklines, SLA breach alerts (Slack/Email)  

```yaml
# .github/workflows/tech-intel.yml (excerpt)
schedule: ["0 6 * * *"]  # daily 06:00 UTC
jobs:
  scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: google/osv-scanner@v1
        with: { format: sarif, output: osv.sarif }
      - uses: github/codeql-action/upload-sarif@v3
        with: { sarif_file: osv.sarif }
```

🔗 **Repo**: `github.com/RishiSakhija/tech-intel` · **Status**: `production` · **License**: `Apache-2.0`

---

### `virtual-shelf` — Curated Knowledge Base & Artifact Registry
<p align="center">
  <img src="./assets/card-virtual-shelf.svg" alt="virtual-shelf — Knowledge Base & Artifacts" width="100%" />
</p>

**Personal library → production artifacts** — every book, paper, and config is queryable.  
- **Books & Papers**: 60+ entries with chapter-level summaries, key quotes, cross-references  
- **Terraform Modules**: 18 battle-tested modules (VPC, EKS/GKE, RDS, IAM, WAF, Observability)  
- **Kubernetes Manifests**: Helm charts + Kustomize overlays for 22 services (ingress, cert-manager, external-dns, monitoring stack)  
- **eBPF Tooling**: bpftrace one-liners, bcc scripts, Cilium network policies — kernel-level observability  
- **Chaos Experiments**: LitmusChaos + Chaos Mesh scenarios (pod kill, network partition, CPU hog, DNS failure)  
- **Search**: Local vector index (sentence-transformers) + SQLite FTS5 for instant recall  

```
virtual-shelf/
├── books/           # markdown + frontmatter (title, author, tags, rating, summary)
├── papers/          # arXiv/ACM/IEEE with PDF mirrors + extracted sections
├── terraform/       # modules/ (aws, gcp, azure) + examples/ + test/
├── k8s/             # base/ + overlays/{dev,staging,prod} + helm/
├── ebpf/            # traces/ + scripts/ + policies/
└── chaos/           # experiments/ + results/ + runbooks/
```

🔗 **Repo**: `github.com/RishiSakhija/virtual-shelf` · **Status**: `active` · **License**: `CC-BY-4.0`

---

## `> stack.current`

| Layer | Technologies |
|-------|--------------|
| **Languages** | Python 3.11+, TypeScript 5+, Rust 1.75+, Go 1.22, Bash |
| **LLM / AI** | OpenAI API, Anthropic API, Groq, Ollama, vLLM, Hugging Face, LangGraph (custom), sentence-transformers |
| **Vector / Search** | FAISS, Chroma, SQLite-vec, BM25 (rank-bm25), hybrid reranking (cross-encoder) |
| **Orchestration** | Kubernetes (k3s/kind), Docker, containerd, systemd, GitHub Actions (self-hosted runners) |
| **Infrastructure** | Terraform, Pulumi (Python), Helm, Kustomize, ArgoCD, Flux |
| **Observability** | OpenTelemetry, Prometheus, Grafana, Loki, Tempo, Pyroscope, eBPF (bpftrace, bcc, Cilium) |
| **Security** | OPA/Gatekeeper, Kyverno, Cosign, Syft, Grype, Trivy, OSV-Scanner, SLSA |
| **Data** | PostgreSQL, SQLite, Redis, DuckDB, ClickHouse, SurrealDB |
| **Messaging** | NATS, Redis Streams, Kafka (KRaft), gRPC, ConnectRPC, WebSockets |

---

## `> principles.source`

> **"Frameworks teach you their opinions. First principles teach you how to think."**

1. **No black boxes** — If I can't explain the control flow in 3 sentences, I rewrite it.
2. **$0 default** — Every system must run on free tiers or local hardware before scaling.
3. **Guardrails > guardrails** — Code enforces policy; humans approve exceptions.
4. **Observability is not optional** — Structured logs, traces, and metrics ship with v0.1.
5. **Automate the boring, amplify the creative** — Agents handle retrieval, synthesis, validation; I decide *what* and *why*.

---

## `> connect`

<p align="center">
  <a href="https://rishisakhija.github.io"><img src="https://img.shields.io/badge/Portfolio-00F0FF?style=for-the-badge&logo=githubpages&logoColor=0D1117" /></a>
  <a href="https://linkedin.com/in/rishisakhija"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=FFFFFF" /></a>
  <a href="mailto:rishisakhija7@gmail.com"><img src="https://img.shields.io/badge/Email-00FF9C?style=for-the-badge&logo=mail.ru&logoColor=0D1117" /></a>
  <a href="https://github.com/RishiSakhija"><img src="https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=FFFFFF" /></a>
</p>

<p align="center">
  <sub>🤖 Pure-static profile — no Actions, no tokens, no cron. SVGs in <code>assets/</code> are hand-crafted, versioned, and always in sync.</sub>
</p>