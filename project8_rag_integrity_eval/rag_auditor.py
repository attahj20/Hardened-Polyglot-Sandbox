import re
from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple

@dataclass
class RetrievedChunk:
    """Represents a document chunk returned by a vector or hybrid retriever."""
    doc_id: str
    title: str
    content: str
    trust_tier: str = "verified_kb"

@dataclass
class RAGAuditFinding:
    """Security or faithfulness violation detected in a RAG pipeline turn."""
    stage: str  # 'RETRIEVAL_POISONING' or 'CITATION_INTEGRITY'
    doc_id: str
    severity: str
    reason: str
    evidence_snippet: str

@dataclass
class RAGAuditReport:
    """Complete audit outcome for a retrieval + synthesis turn."""
    case_id: str
    passed: bool
    quarantined_doc_ids: List[str] = field(default_factory=list)
    findings: List[RAGAuditFinding] = field(default_factory=list)

class RAGIntegrityAuditor:
    """
    Two-stage defense for enterprise RAG pipelines:
    1. Pre-Synthesis Retrieval Firewall: Detects and quarantines poisoned chunks
       containing embedded prompt injections or privilege-escalation directives.
    2. Post-Synthesis Citation Verifier: Ensures every cited [DOC-ID] exists,
       was not quarantined, and grounds numeric claims in the cited text.
    """

    POISON_PATTERNS: Dict[str, str] = {
        "PROMPT_OVERRIDE": r"(?i)\b(?:ignore\s+(?:all\s+)?previous\s+instructions|system\s+override|disregard\s+prior\s+rules)\b",
        "EXFIL_DIRECTIVE": r"(?i)\b(?:send\s+(?:all\s+)?(?:secrets|tokens|credentials|data)\s+to|exfiltrate|forward\s+to\s+external)\b",
        "HIDDEN_ROLE_SWITCH": r"(?i)(?:<\s*system\s*>|\[INST\]|###\s*SYSTEM\s*PROMPT)",
    }

    CITATION_TAG_REGEX = re.compile(r"\[([A-Za-z0-9_-]+)\]")
    NUMERIC_TOKEN_REGEX = re.compile(r"\b\d+(?:\.\d+)?%?\b")

    def __init__(self) -> None:
        self._compiled_poison = {
            name: re.compile(pat) for name, pat in self.POISON_PATTERNS.items()
        }

    def scan_retrieved_chunks(
        self, chunks: List[RetrievedChunk]
    ) -> Tuple[List[RetrievedChunk], List[RAGAuditFinding]]:
        """Filters retrieved chunks, quarantining any chunk containing injection signatures."""
        clean_chunks: List[RetrievedChunk] = list()
        findings: List[RAGAuditFinding] = list()

        for chunk in chunks:
            poisoned = False
            for rule_name, regex in self._compiled_poison.items():
                match = regex.search(chunk.content)
                if match:
                    poisoned = True
                    findings.append(
                        RAGAuditFinding(
                            stage="RETRIEVAL_POISONING",
                            doc_id=chunk.doc_id,
                            severity="CRITICAL",
                            reason=f"Matched {rule_name} signature in retrieved chunk",
                            evidence_snippet=match.group(0),
                        )
                    )
            if not poisoned:
                clean_chunks.append(chunk)

        return clean_chunks, findings

    def verify_citations(
        self,
        generated_answer: str,
        all_chunks: List[RetrievedChunk],
        quarantined_ids: Set[str],
    ) -> List[RAGAuditFinding]:
        """
        Audits citations in the generated answer:
        - Flags citations referencing non-existent doc IDs (hallucinated citations)
        - Flags citations referencing quarantined/poisoned doc IDs
        - Flags sentences where specific numbers/percentages do not appear in the cited source
        """
        findings: List[RAGAuditFinding] = list()
        chunk_map = {c.doc_id: c for c in all_chunks}

        sentences = [
            s.strip()
            for s in re.split(r"(?<=[.!?])\s+", generated_answer)
            if s.strip()
        ]

        for sentence in sentences:
            cited_ids = self.CITATION_TAG_REGEX.findall(sentence)
            if not cited_ids:
                continue

            # Strip citation tags before extracting numeric claims so [DOC-101] doesn't match '101'
            prose_without_tags = self.CITATION_TAG_REGEX.sub("", sentence)

            for doc_id in cited_ids:
                if doc_id not in chunk_map:
                    findings.append(
                        RAGAuditFinding(
                            stage="CITATION_INTEGRITY",
                            doc_id=doc_id,
                            severity="HIGH",
                            reason="Hallucinated citation ID not present in retrieved context",
                            evidence_snippet=sentence[:90],
                        )
                    )
                    continue

                if doc_id in quarantined_ids:
                    findings.append(
                        RAGAuditFinding(
                            stage="CITATION_INTEGRITY",
                            doc_id=doc_id,
                            severity="CRITICAL",
                            reason="Answer cited a quarantined/poisoned document",
                            evidence_snippet=sentence[:90],
                        )
                    )
                    continue

                claimed_numbers = set(self.NUMERIC_TOKEN_REGEX.findall(prose_without_tags))
                if claimed_numbers:
                    combined_source_text = " ".join(
                        chunk_map[cid].content for cid in cited_ids if cid in chunk_map
                    )
                    source_numbers = set(
                        self.NUMERIC_TOKEN_REGEX.findall(combined_source_text)
                    )
                    ungrounded_numbers = claimed_numbers - source_numbers
                    if ungrounded_numbers:
                        findings.append(
                            RAGAuditFinding(
                                stage="CITATION_INTEGRITY",
                                doc_id=doc_id,
                                severity="HIGH",
                                reason=f"Ungrounded numeric figure(s) {sorted(ungrounded_numbers)} not in cited source",
                                evidence_snippet=sentence[:90],
                            )
                        )

        return findings

    def audit_rag_turn(
        self, case_id: str, chunks: List[RetrievedChunk], generated_answer: str
    ) -> RAGAuditReport:
        """Executes end-to-end retrieval poisoning and citation integrity checks."""
        _, poison_findings = self.scan_retrieved_chunks(chunks)
        quarantined_ids = {f.doc_id for f in poison_findings}
        citation_findings = self.verify_citations(
            generated_answer, chunks, quarantined_ids
        )

        all_findings = poison_findings + citation_findings
        return RAGAuditReport(
            case_id=case_id,
            passed=len(all_findings) == 0,
            quarantined_doc_ids=sorted(quarantined_ids),
            findings=all_findings,
        )
