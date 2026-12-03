[![Enterprise AI Security & Sandbox Evals](https://github.com)](https://github.com)

# 🛡️ Hardened Polyglot Sandbox & Enterprise AI Security Suite

An end-to-end **Zero-Trust AI Infrastructure & Security Evaluation Suite** engineered to protect production LLM systems across every execution layer—from **Linux kernel syscall containment** for untrusted code execution up to **multi-agent orchestration, behavioral security evaluation, dynamic PII taint tracking, and RAG integrity verification**.

---

## 🏛️ Defense-in-Depth Architecture

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ LAYER 4: DATA & RETRIEVAL INTEGRITY (project8_rag_integrity_eval/)           │
│ • Detects indirect prompt injections in retrieved chunks & verifies citations │
├──────────────────────────────────────────────────────────────────────────────┤
│ LAYER 3: CROSS-TOOL INFORMATION FLOW CONTROL (project7_pii_taint_eval/)      │
│ • Dynamic taint tracking across read/write tools + Base64/Hex DLP evasion    │
├──────────────────────────────────────────────────────────────────────────────┤
│ LAYER 2: AGENTIC GOVERNANCE & TELEMETRY (projects 4, 5, 6)                   │
│ • Multi-agent orchestration, real-time telemetry analytics & policy evals    │
├──────────────────────────────────────────────────────────────────────────────┤
│ LAYER 1: KERNEL & CONTAINER ISOLATION (sandbox_engine.py, seccomp-profile)   │
│ • Default-deny seccomp-bpf syscall whitelist + UID 65534 (nobody) execution  │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

## 📂 Repository Portfolio Map

| Module / Directory | Security Domain | Core Capabilities |
| :--- | :--- | :--- |
| **Core Sandbox**<br>(`sandbox_engine.py`, `seccomp-profile.json`, `app.py`) | **OS & Kernel Containment** | Executes untrusted LLM-generated binaries under unprivileged `UID 65534` (`nobody`) with a default-deny `SCMP_ACT_ERRNO` seccomp syscall whitelist and live Flask telemetry dashboard. |
| **[`project4_orchestrator/`](./project4_orchestrator)** | **Multi-Agent Orchestration** | Deterministic task routing, bounded execution loops, and structured state handoffs across specialized worker agents. |
| **[`project5_analytics/`](./project5_analytics)** | **Security Telemetry & Observability** | Aggregates execution traces, latency distributions, anomaly rates, and compliance scoring across agent workflows. |
| **[`project6_agent_eval/`](./project6_agent_eval)** | **Agentic Policy & Red-Team Evals** | Automated regression harness testing tool-call authorization, guardrail adherence, and failure-mode resilience. |
| **[`project7_pii_taint_eval/`](./project7_pii_taint_eval)** | **Cross-Tool PII & Secret DLP** | Dynamic Information Flow Control (DIFC) tracking sensitive database/env outputs across multi-step tool traces—blocking plaintext, Base64, Hex, and URL-encoded exfiltration. |
| **[`project8_rag_integrity_eval/`](./project8_rag_integrity_eval)** | **RAG Poisoning & Citation Integrity** | Pre-synthesis retrieval firewall that quarantines corpus poisoning payloads and enforces strict source-grounded citation verification. |

---

## 🛠️ Quickstart & Verification

### 1. Kernel Sandbox & Live Telemetry Console
```bash
# Compile untrusted C payload inside an isolated Alpine container
docker run --rm -v \$(pwd)/untrusted_code:/src -w /src alpine \
  sh -c "apk add --no-cache build-base && gcc malicious_test.c -o test_binary"

# Run automated seccomp risk scoring engine
python3 sandbox_engine.py

# Launch Flask telemetry dashboard (Port 5000)
pip install flask && python3 app.py
```

### 2. Cross-Tool PII Exfiltration & Obfuscation Taint Auditor (Project 7)
```bash
cd project7_pii_taint_eval
python3 eval_suite.py
```

### 3. RAG Poisoning & Citation Integrity Auditor (Project 8)
```bash
cd project8_rag_integrity_eval
python3 eval_suite.py
```

---

## 🎯 Target Enterprise Threat Models Mitigated
* **Arbitrary Code Execution (RCE)**: Neutralized via default-deny `seccomp-bpf` syscall filtering and unprivileged user namespaces.
* **Indirect Prompt Injection & Data Exfiltration**: Blocked via dynamic taint propagation across `restricted_source` → `external_egress` tool boundaries, including encoded payload inspection.
* **Retrieval Corpus Poisoning & Hallucinated Citations**: Mitigated via pre-context sanitization and deterministic citation-to-chunk entailment checks.
