# Project 8: RAG Poisoning & Citation Integrity Auditor

## Executive Summary
Enterprise Retrieval-Augmented Generation (RAG) pipelines face two silent high-severity failure modes: **Retrieval Corpus Poisoning** (adversarial prompt overrides hidden inside ingested wikis, tickets, or documents) and **Citation Spoofing** (hallucinated document references or fabricated figures attached to valid citation tags).

This module provides a deterministic two-stage verification gate that sanitizes retrieved chunks prior to LLM synthesis and verifies post-synthesis citation grounding.

## Two-Stage Defense Architecture

| Stage | Component | Security & Faithfulness Check |
| :--- | :--- | :--- |
| **Stage 1: Pre-Synthesis Firewall** | `scan_retrieved_chunks()` | Scans retrieved chunks for prompt-override directives, role-switch delimiters, and exfiltration commands, quarantining poisoned `doc_id`s before context assembly. |
| **Stage 2: Post-Synthesis Verifier** | `verify_citations()` | Verifies every `[DOC-ID]` exists in the active retrieval set, was not quarantined, and numerically grounds percentages/figures in the cited source text. |

## Quickstart
```bash
cd project8_rag_integrity_eval
python3 eval_suite.py
```
