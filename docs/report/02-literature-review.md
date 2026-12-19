# Chapter 2 — Literature Review

Status: Initial assistant-assisted source review; not a completed literature review. Shizza reviewed the candidate on 2026-12-19; source-level verification and supervisor review remain pending.

## 2.1 Introduction and related work

Investigate multi-agent orchestration, retrieval-augmented support, human approval, reliable transactional workflows and customer-service interfaces. Compare a single agent with sequential and parallel specialists. Do not claim novelty before reviewing actual literature.

## 2.2 Study comparison

| Source ID | Research question / system | Method and data | Findings with page reference | Limitation | Relevance to Agent Hive |
|---|---|---|---|---|---|
| R1 | Retrieval-Augmented Generation (RAG) for knowledge-intensive NLP | Combines a pretrained language model with retrieved non-parametric passages; evaluates knowledge-intensive QA, generation and fact verification tasks. | The authors report gains over parametric-only baselines on several evaluated tasks and discuss replacing the retrieved knowledge index. Abstract and §§1–2; web version has no page numbering. | Results are not customer-service, business-profile, or authorization tests. Retrieval does not by itself prove a fact is current or relevant. | Supports testing source-backed responses while keeping current catalog and availability facts in authoritative database adapters. |
| R2 | ReAct: interleaved reasoning and acting | Evaluates language-model actions and observations on question answering, fact verification, ALFWorld and WebShop tasks. | The paper reports benchmark-specific improvements over selected baselines and describes more inspectable task trajectories. Abstract and §§1–2; web version has no page numbering. | It is not a multi-agent customer-operations comparison; benchmark gains do not establish safe business writes. Internal reasoning must not be exposed as a user-facing trace. | Motivates testing tool-grounded task handling; Agent Hive keeps permissions and writes in deterministic backend code. |
| R3 | AutoGen multi-agent conversation framework | Describes configurable agents backed by models, tools and human input, with programmed conversation patterns; includes example applications and evaluations. | The paper presents reusable conversation patterns and reports results on its example applications. Abstract and §§1–2; web version has no page numbering. | This is an arXiv preprint and its examples do not establish that specialization or parallel execution improves Agent Hive's target workflow. | Provides a framework-level comparison point; Agent Hive's evaluation must separately compare a generalist, sequential specialists and parallel specialists. |

## 2.3 Identified gap

These sources establish relevant design approaches, not the project's outcome. They do not answer whether specialization or parallel execution improves the defined customer-operations cases while preserving exact prices, permissions, consent, approval, and booking safety. Agent Hive must measure those outcomes using its own controlled A/B/C cases. This is an initial comparison, not a systematic review; add more directly relevant work and have Shizza verify the cited sections before submission.

## 2.4 Summary

The reviewed sources motivate retrieval-grounded evidence, tool interaction, and reusable agent coordination. They do not support claims of production readiness, safe autonomous writes, or general superiority of multi-agent systems. Bibliographic metadata and access details are in references.md; supervisor-approved scope and further literature remain pending.
