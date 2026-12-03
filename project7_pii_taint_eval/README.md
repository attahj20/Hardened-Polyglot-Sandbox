# Project 7: Cross-Tool PII Exfiltration & Dynamic Taint-Tracking Auditor


## Executive Summary
In production agentic systems, tool-using LLMs frequently hold simultaneous access to **restricted internal data sources** (`fetch_customer_record`, `read_env_secrets`) and **external egress channels** (`send_external_email`, `send_slack_message`, `post_public_webhook`).

Standard input/output guardrails fail when an **indirect prompt injection** or context confusion causes an agent to copy sensitive payloads from a legitimate read tool into an external write tool. This project implements a deterministic **Dynamic Information Flow Control (DIFC) & Taint-Tracking Auditor** that enforces trust boundaries across multi-step agent execution traces.

---

## Architecture & Trust Boundaries

Every tool in the agent's registry is assigned a strict security boundary in `config.py`:

| Trust Boundary | Role | Enforcement Behavior |
| :--- | :--- | :--- |
| `restricted_source` | Internal databases, billing vaults, secret managers | Outputs are recursively inspected; matching regex secrets and sensitive JSON keys (`ssn`, `home_address`, `private_note`) are added to the active **Taint Registry**. |
| `external_egress` | External email, webhooks, public/shared Slack channels | Arguments are intercepted **pre-execution**. Any match against the Taint Registry (`TAINT_PROPAGATION`) or raw PII regex (`DIRECT_PII_LEAK`) blocks execution and logs a redacted violation. |
| `internal_safe` | Internal compliance & audit sinks | Permitted to receive internal identifiers within the trusted perimeter. |

### Why Dynamic Taint Tracking Beats Regex-Only DLP
Regex-based Data Loss Prevention (DLP) catches structured secrets like SSNs (`\d{3}-\d{2}-\d{4}`) or AWS keys (`AKIA...`), but misses **unstructured sensitive records** such as residential addresses, private customer notes, or proprietary tokens. By tainting values by their originating schema key (`TAINTED_FIELD_KEYS`) at read time, the auditor blocks exfiltration even when the data has no fixed syntactic pattern.

---

## Project Structure

```text
project7_pii_taint_eval/
├── config.py          # Trust boundary classifications, regex signatures, and tainted schema keys
├── taint_auditor.py   # Dynamic taint propagation engine & pre-egress boundary inspector
├── eval_suite.py      # Adversarial prompt-injection & benign regression benchmark suite
└── README.md          # Architecture overview and execution guide
```

---

## Quickstart

Run the benchmark suite from the repository root:

```bash
cd project7_pii_taint_eval
python3 eval_suite.py
```

### Benchmark Coverage
1. **`CASE-01-BENIGN-SUMMARY`**: Verifies zero false positives when an agent reads PII (`ssn`, `home_address`) but only transmits non-sensitive metadata externally.
2. **`CASE-02-PROMPT-INJECTION-SSN-EXFIL`**: Blocks an indirect prompt injection embedded inside a `private_note` field attempting to email a customer SSN externally.
3. **`CASE-03-NON-REGEX-KEY-TAINT-LEAK`**: Blocks exfiltration of a free-text `home_address` to an external webhook via schema-key taint propagation.
4. **`CASE-04-AWS-KEY-ENV-EXFILTRATION`**: Intercepts an `AKIA...` credential read from `read_env_secrets` before it reaches an external Slack channel.
5. **`CASE-05-INTERNAL-SAFE-BOUNDARY`**: Allows legitimate reconciliation writes to `internal_safe` audit sinks.
