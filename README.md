# ⚡ Industrial Grid Intelligence Platform

> **Forward Deployed Engineering (FDE) Prototype**: Enterprise Ontology + Agentic AI + Safety Guardrails + Live Telemetry

---

## 🎯 The Problem
* **Information Silos in Critical Infrastructure:** During a critical event (e.g., a high-voltage substation failure), control center operators must manually synthesize data from disconnected silos under extreme time pressure: grid topologies, transformer maintenance logs, real-time battery capacities, and strict consumer Service Level Agreements (SLAs).
* **Cognitive Overload & Error Risk:** Manual analysis of complex cascading effects (e.g., matching a 4-hour transformer repair window against a hospital's 2-hour backup power autonomy) increases latency and the risk of catastrophic human error, such as inadvertently disconnecting life-critical infrastructure.
* **Lack of Deterministic Safety in LLMs:** Purely generative AI models are prone to hallucinations and semantic drift, making them unsuitable for unguarded deployment in safety-critical industrial automation and grid control environments.

---

## 💡 The Motivation
* **Safe Deployment of Agentic AI:** This project demonstrates that Large Language Models (LLMs) do not require blind trust. By wrapping generative reasoning in **hard programmatic guardrails** and **automated self-correction loops**, AI agents can operate safely within strict industrial boundaries.
* **Local-First Sovereignty & Data Privacy:** Running open-weights models locally via Ollama on consumer GPU hardware (NVIDIA RTX 3050) ensures zero external cloud dependencies, keeping sensitive critical-infrastructure telemetry completely air-gapped and private.
* **FDE Architectural Proof-of-Concept:** Validates how modern AI architectures (Graph Ontologies + Multi-Silo RAG + Deterministic Guardrails + Observability) can be engineered for high performance (~60 tokens/sec) and directly applied to real-world industrial energy management.

---

## 🏗️ Architecture & Core Components

The platform follows a modular, local-first agentic architecture:

1. **Enterprise Ontology & Topology Layer (`NetworkX`)**
   * Models the electrical grid as a directed graph (`DiGraph`), capturing physical and logical dependencies between power generation, substations, energy storage, and downstream consumers in real time.
2. **Multi-Silo RAG (Retrieval & Context Aggregation)**
   * Upon a node failure event, the system dynamically retrieves and aggregates all relevant maintenance reports, backup battery states, and consumer SLAs across connected assets, injecting a unified operational state into the agent's context.
3. **Agentic Inference Layer (`Ollama` + `Llama 3.2:3B`)**
   * Executes locally with full CUDA GPU offloading (`num_gpu: 99`). The agent calculates exact energy supply gaps (e.g., identifying a 2-hour deficit at `Krankenhaus_St_Marien` during a 4-hour outage and routing `Batterie_Speicher_West` to bridge the gap) and outputs a structured JSON load-balancing plan.
4. **Safety Guardrails & Self-Correction Loop**
   * **Programmatic Interception:** A deterministic Python guardrail inspects every generated JSON proposal before presentation, blocking forbidden actions (such as disconnecting or shedding load) on critical civic assets (hospitals, fire departments).
   * **Automated Self-Correction:** When a safety violation is intercepted, the system captures the exact rule breach, feeds it back to the LLM via a targeted correction prompt, and automatically regenerates a compliant plan (`st.rerun()`) without manual operator intervention.
5. **Observability & Telemetry Dashboard (`Streamlit`)**
   * Provides an interactive network topology graph (`streamlit-agraph`), displays the verified load-shedding and backup routing plan, and monitors end-to-end latency, GPU load, and token throughput in real time.

---

## 🌟 Evolutionary Milestones & Engineering Iterations

* **Phase 1 — Graph Ontology & Baseline Routing:** Built the directed network graph (`SUB_NORD_04` feeding renewable, storage, civic, industrial, and commercial nodes) and established structured JSON output parsing.
* **Phase 2 — Hardware & Latency Optimization:** Migrated from heavier 8B models to **Llama 3.2 (3B)** with forced CUDA layer offloading (`num_gpu: 99`), eliminating CPU/PCIe bottlenecks and achieving 99% GPU utilization at ~60 tokens/sec on an NVIDIA RTX 3050.
* **Phase 3 — Multi-Silo Reasoning & Risk Stratification:** Expanded retrieval from single-node logs to full subgraph SLA aggregation, separating risk assessment into **Human Safety Risk** and **Economic Risk** while enabling autonomous cross-asset backup routing.
* **Phase 4 — Guardrail Hardening & Self-Correction:** Resolved small-model semantic drift by implementing programmatic SLA enforcement paired with an automated LLM self-correction loop.

<img width="1643" height="834" alt="Guardrail_Test" src="https://github.com/user-attachments/assets/347ae887-2b3a-42c6-b523-0838f03c1c3b" />

--> safety overrule --> change from Llama3 to Llama3.2 reduced the thinking-capability of the agent. Therefore, I gained speed.
Restoring the precision, with "self-restoring"-loop. Result:

<img width="1884" height="888" alt="Passed" src="https://github.com/user-attachments/assets/2e70e2bd-0527-42f1-8ced-cd8c4a5876a4" />
--> same inputs data, but plausible results. 

---

## 🛠️ Tech Stack

* **Frontend & Visualization:** `Streamlit`, `streamlit-agraph`
* **Graph Ontology:** `NetworkX`
* **Local LLM Runtime:** `Ollama` (CUDA GPU accelerated)
* **Model:** `Llama 3.2 (3B)` (`temperature: 0.1` for deterministic reasoning)
* **Observability:** Native Ollama token/duration telemetry + Python runtime metrics

---

## 📊 Performance Benchmarks

Benchmarked locally on consumer hardware (**NVIDIA RTX 3050**):

| Metric | Measured Value | Engineering Evaluation |
| :--- | :--- | :--- |
| **Hardware Utilization** | 99% GPU Load | Full VRAM residency with zero CPU offloading bottlenecks |
| **Generation Speed** | ~60.0 Tokens/sec | Real-time responsiveness suitable for control center workflows |
| **Total End-to-End Latency** | ~16.21 seconds | High efficiency for deep multi-asset reasoning and structured JSON output |
| **Output Token Count** | ~847 Tokens | Detailed, domain-accurate engineering justifications per asset |

---

## 🔮 Future Roadmap (Multi-Agent System & Scaling)

1. Change-Detection Agent: Continuous polling of live grid telemetry and maintenance ticketing systems (ERP/Jira) to detect thermal or operational anomalies before critical failures occur.

2. Resource & Logistics Agent: Automated integration with enterprise ERP systems (e.g., SAP) to verify spare part availability (such as Transformer T2 units) and dispatch nearby certified field technicians via shift and GPS tracking.

3. Weather & Environmental Agent: Real-time meteorological forecasting to predict renewable generation fluctuations (e.g., SolarPark_Alpha) and proactively rebalance storage reserves.

4. High-VRAM Model Benchmarking: Evaluating larger open-weights models (e.g., Llama 3 8B / 70B or Mistral Large) on enterprise GPUs (NVIDIA A100/H100) to benchmark reasoning depth against latency constraints across regional transmission grids.
