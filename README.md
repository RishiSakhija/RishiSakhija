<p align="center">
  <img src="assets/hero-banner.svg" alt="Rishi Sakhija - Autonomous Systems Architect" width="100%">
</p>

<p align="center">
  <a href="https://github.com/RishiSakhija"><img src="https://img.shields.io/badge/GitHub-RishiSakhija-58a6ff?style=for-the-badge&logo=github" alt="GitHub"></a>
  <a href="https://linkedin.com/in/rishisakhija"><img src="https://img.shields.io/badge/LinkedIn-rishisakhija-0a66c2?style=for-the-badge&logo=linkedin" alt="LinkedIn"></a>
  <a href="https://twitter.com/rishisakhija"><img src="https://img.shields.io/badge/Twitter-@rishisakhija-1da1f2?style=for-the-badge&logo=twitter" alt="Twitter"></a>
  <a href="mailto:rishi@sakhija.dev"><img src="https://img.shields.io/badge/Email-rishi@sakhija.dev-f78166?style=for-the-badge&logo=mail.ru" alt="Email"></a>
</p>

<p align="center">
  <img src="assets/agent-orchestration.svg" alt="Agent Orchestration Language Distribution" width="100%">
</p>

---

## 🧠 About Me

**Autonomous Systems Architect** specializing in **agentic automation**, **developer experience**, and **self-healing infrastructure**. I build systems that think, act, and evolve—reducing human operational burden through intelligent agents, policy-as-code, and event-driven architectures.

```python
class RishiSakhija:
    role = "Autonomous Systems Architect"
    focus = ["Agentic Automation", "Developer Experience", "Platform Engineering"]
    stack = {
        "languages": ["Python", "TypeScript", "Rust", "Go"],
        "platforms": ["Kubernetes", "AWS", "GCP", "Azure"],
        "tools": ["Terraform", "Helm", "ArgoCD", "SigNoz", "eBPF"],
        "paradigms": ["Event-Driven", "GitOps", "Policy-as-Code", "Observability-First"]
    }
    currently_building = "rishi-OS: Autonomous Agent Runtime"
```

---

## 🚀 Featured Projects

### ⚡ [rishi-OS](https://github.com/RishiSakhija/rishi-os) — Autonomous Agent Runtime
<p align="center">
  <img src="assets/card-rishi-os.svg" alt="rishi-OS Card" width="100%">
</p>

A **self-healing, event-driven agent orchestration platform** built for autonomous operations:
- **Multi-agent coordination** with Planner → Executor → Monitor → Critic loops
- **Policy-as-code** governance via OPA/Rego with real-time enforcement
- **Self-healing** through eBPF-based observability and automated remediation
- **GitOps-native** deployment with ArgoCD + Kustomize + Helm
- **Language**: Rust (core) + Python (agents) + TypeScript (dashboard)

```rust
// Agent loop example
async fn agent_loop(&mut self) -> Result<()> {
    loop {
        let observation = self.observe().await?;
        let plan = self.planner.plan(observation).await?;
        let result = self.executor.execute(plan).await?;
        self.critic.evaluate(result).await?;
        self.monitor.record_metrics().await?;
    }
}
```

### 🔍 [tech-intel](https://github.com/RishiSakhija/tech-intel) — Automated Dependency & Vulnerability Intelligence
<p align="center">
  <img src="assets/card-tech-intel.svg" alt="Tech Intel Card" width="100%">
</p>

**Continuous security posture management** across all repositories:
- **OSV.dev + Dependabot** integration for real-time vulnerability scanning
- **Automated PR generation** with semantic version updates and changelogs
- **Policy enforcement** for license compliance and supply chain security
- **Dashboard** with repository health scores, trend analysis, and SLA tracking
- **Slack/Teams/PagerDuty** alerts for critical findings

### 📚 [virtual-shelf](https://github.com/RishiSakhija/virtual-shelf) — Curated Knowledge Base & Artifact Registry
<p align="center">
  <img src="assets/card-virtual-shelf.svg" alt="Virtual Shelf Card" width="100%">
</p>

**Personal knowledge management** meets **infrastructure-as-code**:
- **Curated technical library** with 50+ books, papers, and references
- **Reusable Terraform modules** (AWS, GCP, Azure) — 12 production-grade modules
- **Kubernetes manifests** — Helm charts + Kustomize overlays for 17 services
- **eBPF tooling** — bpftrace/bcc scripts for kernel-level observability
- **Chaos engineering** — LitmusChaos experiments integrated in CI/CD

---

## 📊 Live Telemetry

<p align="center">
  <img src="assets/live-commits.svg" alt="Live Commits" width="100%">
</p>

> **All SVGs above are regenerated hourly** via GitHub Actions (`.github/workflows/telemetry-sync.yml`) using live GitHub API data. The `scripts/sync_telemetry.py` fetches contributions, language stats, recent commits, and repository health—then renders updated SVGs with animated charts.

---

## 🛠️ Tech Stack Deep Dive

| Category | Technologies |
|----------|-------------|
| **Languages** | Python 3.11+, TypeScript 5+, Rust 1.75+, Go 1.21+ |
| **Runtime/Orchestration** | Kubernetes, K3s, Nomad, Docker, containerd |
| **Infrastructure** | Terraform, Pulumi, Crossplane, Helm, Kustomize |
| **GitOps/CD** | ArgoCD, Flux, Tekton, GitHub Actions, GitLab CI |
| **Observability** | SigNoz, OpenTelemetry, Prometheus, Grafana, eBPF (bpftrace, bcc, Cilium) |
| **Security** | OPA/Gatekeeper, Kyverno, Cosign, Syft, Grype, OSV-Scanner |
| **Messaging** | NATS, Kafka, Redis Streams, gRPC, ConnectRPC |
| **Databases** | PostgreSQL, Redis, etcd, SurrealDB, ClickHouse |
| **AI/ML** | LangChain, LangGraph, Ollama, vLLM, Hugging Face, ONNX Runtime |

---

## 🏗️ Architecture Philosophy

```mermaid
graph TD
    A[Event Source] --> B[Event Gateway]
    B --> C{Policy Engine<br/>OPA/Rego}
    C -->|Allow| D[Agent Orchestrator]
    C -->|Deny| E[Audit Log]
    D --> F[Planner Agent]
    D --> G[Executor Agent]
    D --> H[Monitor Agent]
    D --> I[Critic Agent]
    F --> J[Action Plan]
    G --> K[Execution]
    H --> L[Metrics/Traces/Logs]
    I --> M[Evaluation]
    L --> N[Observability Stack]
    M --> D
    K --> L
```

**Core Principles:**
1. **Observability-First** — Every system emits structured telemetry by default
2. **Policy-as-Code** — Governance encoded, versioned, and enforced automatically
3. **Self-Healing** — Detect → Diagnose → Remediate without human intervention
4. **GitOps-Native** — Desired state in Git, reality converges automatically
5. **Agentic by Default** — Autonomous agents handle routine operations

---

## 📈 Contribution Graph

<p align="center">
  <img src="https://github-readme-activity-graph.vercel.app/graph?username=RishiSakhija&theme=github-dark&hide_border=true&area=true" alt="Contribution Graph" width="100%">
</p>

---

## 🎯 Current Focus (2026)

- 🧠 **rishi-OS v0.2** — Distributed agent consensus, WASM sandboxing, multi-cluster federation
- 🔐 **Zero-Trust Supply Chain** — SLSA Level 3, Sigstore keyless signing, SBOM generation
- 📊 **Unified Observability** — OpenTelemetry-native, eBPF-enhanced, cost-optimized
- 🤖 **AI-Augmented Operations** — LLM-assisted incident response, automated runbook generation

---

## 🤝 Let's Collaborate

I'm always open to discussing:
- **Agentic architectures** and multi-agent systems
- **Platform engineering** and developer experience
- **Observability** and eBPF-based tooling
- **Security** and supply chain hardening
- **Open source** sustainability and governance

<p align="center">
  <a href="https://cal.com/rishisakhija/30min"><img src="https://img.shields.io/badge/Schedule%20a%20Chat-30%20min-58a6ff?style=for-the-badge&logo=calendly" alt="Schedule a Chat"></a>
</p>

---

<p align="center">
  <sub>🤖 This profile is <b>autonomously maintained</b> — SVGs regenerated hourly via GitHub Actions • Last sync: <span id="last-sync">loading...</span></sub>
</p>

<script>
  // Client-side last sync update (for raw.githack.com / GitHub Pages viewing)
  fetch('https://api.github.com/repos/RishiSakhija/RishiSakhija/commits?per_page=1&path=.github/workflows/telemetry-sync.yml')
    .then(r => r.json())
    .then(d => {
      if (d[0]) {
        const date = new Date(d[0].commit.author.date);
        document.getElementById('last-sync').textContent = date.toISOString().replace('T', ' ').slice(0, 19) + ' UTC';
      }
    })
    .catch(() => document.getElementById('last-sync').textContent = 'check Actions tab');
</script>