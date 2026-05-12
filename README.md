# Autonomous Data Quality & Self-Healing Platform

## Project Overview
This project implements an enterprise-grade autonomous data platform capable of intelligent ingestion, automated validation, anomaly detection, and self-healing. Leveraging LLMs (Grok's Llama 3.1 8b) and LangGraph, the system can reason about data quality failures and autonomously remediate them.

## Core Features
- **Autonomous Ingestion**: Schema-agnostic ingestion for CSV and JSON.
- **AI Rule Generation**: Dynamic creation of Great Expectations suites using LLMs.
- **Self-Healing Workflows**: Automated error diagnosis and remediation using LangGraph.
- **Privacy Governance**: Automated PII detection and classification.
- **Observability**: Statistical profiling and anomaly detection.

## Lab 1: Autonomous Ingestion Agent
The first module focuses on building a resilient ingestion pipeline that:
1. Detects schema automatically.
2. Validates records against basic constraints.
3. Quarantines invalid data for manual/AI review.
4. Stores valid data in a processed zone.

## Installation
```bash
pip install pandas pyarrow fastparquet great_expectations groq langgraph langchain ydata-profiling scikit-learn matplotlib
```

## Environment Setup
Ensure a `.env` file exists with the following:
```env
GROQ_API_KEY=your_api_key_here
```
