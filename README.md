# Customer onboarding agentic AI - Framework comparison

## 1. Problem

Banks and fintechs face **high friction in onboarding customers**:

- Multiple compliance checks (KYC, AML, sanctions screening).
- Risk assessments that require judgment.
- Manual reviews that slow down customer experience.
- Static rule-based systems that are rigid and hard to adapt.

## 2. Solution

This **proof-of-concept agentic AI system**  automates **customer onboarding** using an **agent graph architecture**:

- **Agents** represent logical decision points (KYC, Sanctions, Risk, Decision).
- **Functions/tools** perform deterministic tasks (ID validation, sanctions lookup).
- **Reasoning Agents** (powered by LLMs) handle **risk evaluation** and **final decision-making**, producing **explanations** for each outcome.

The result: a flexible, explainable, and modular onboarding process that can adapt to new regulations and customer profiles.

## 3. How It Works

1. **KYC Node** checks ID validity and proof of address.
2. **Sanctions Node** screens against watchlists.
3. **Risk Agent (LLM)** reasons about customer risk (e.g., income level, age, profile context), and determines a risk level (*High, medium, low*).
4. **Decision Agent (LLM)** weighs all inputs, makes a decision (*Approve, Escalate, Reject*), and provides a justification.

The workflow is modeled as a **graph of agents and tools**, making it visual, auditable, and modular.

## 4. Benefits

- **Explainability** → every decision includes reasoning, helping compliance teams and auditors.
- **Flexibility** → easily extend the graph with new agents (e.g., Fraud Check Agent, Enhanced Due Diligence).
- **Reusability** → the same subgraphs (KYC, Sanctions, Risk) can be used in other workflows like loan approval or fraud monitoring.
- **Speed & Efficiency** → reduces manual intervention, accelerates customer onboarding.

## 5. Why This Matters

- Traditional ML systems are good at classification but **opaque and rigid**.
- Rule-based systems are **inflexible**.
- Our system combines **deterministic checks** (tools) with **agentic reasoning** (LLMs), offering the **best of both worlds**.
