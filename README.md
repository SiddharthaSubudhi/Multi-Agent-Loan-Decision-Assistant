# Multi-Agent Loan Decision Assistant

![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![LangGraph](https://img.shields.io/badge/LangGraph-Multi--Agent-orange)
![Claude](https://img.shields.io/badge/Claude-LLM-purple)
![MySQL](https://img.shields.io/badge/MySQL-Database-blue)

A production-oriented **Multi-Agent AI application** built using **LangGraph, Claude API, FastAPI, and MySQL** to simulate an explainable loan evaluation workflow.

> **Note:** This is a learning project created to understand modern AI application architecture, agent orchestration, API development, and production-oriented software engineering practices. It is **not** intended to replace real banking decision systems.

---

# Business Problem

Traditional AI applications often rely on a single Large Language Model (LLM) prompt to perform an entire business workflow.

This project explores a **multi-agent architecture**, where specialized AI agents collaborate to analyze customer information, assess financial risk, and generate explainable loan recommendations.

The objective is to demonstrate how modern AI applications can be designed using modular workflows instead of monolithic prompts.

---

# Solution Overview

The application consists of multiple AI agents orchestrated using **LangGraph**.

Each agent is responsible for a specific business capability.

- Customer Profile Analysis
- Financial Risk Assessment
- Loan Decision Generation

The workflow is exposed through a **FastAPI** REST API, while **MySQL** stores application data and audit information.

---

# Architecture

```

                User
                  │
                  ▼
             FastAPI API
                  │
                  ▼
          Request Validation
                  │
                  ▼
            LangGraph Engine
      ┌───────────┼───────────┐
      ▼           ▼           ▼
 Profile Agent  Risk Agent  Decision Agent
      │           │           │
      └───────────┼───────────┘
                  ▼
             Claude API
                  │
                  ▼
        Structured Recommendation
                  │
                  ▼
             MySQL Database
                  │
                  ▼
             API Response

```

---

# Key Features

- Multi-Agent Workflow using LangGraph
- Explainable AI recommendations
- FastAPI REST APIs
- Claude API integration
- MySQL persistence
- Audit trail logging
- Modular software architecture
- Production-oriented project structure

---

# Technology Stack

| Category | Technologies |
|----------|--------------|
| Programming | Python |
| AI Framework | LangGraph |
| LLM | Claude API |
| Backend | FastAPI |
| Database | MySQL |
| API Testing | Swagger UI |
| Validation | Pydantic |

---

# Project Structure

```

app/
├── agents/
├── api/
├── models/
├── services/
├── database/
├── graph/
├── utils/

tests/

config/

```

---

# Workflow

1. User submits loan application.
2. FastAPI validates the request.
3. LangGraph orchestrates agent execution.
4. Profile Agent analyzes customer information.
5. Risk Agent evaluates financial information.
6. Decision Agent generates the final recommendation.
7. Claude API produces explainable reasoning.
8. Results are stored in MySQL.
9. API returns the structured response.

---

# Sample API

## Request

POST /loan/apply

```json
{
    "customer_name":"John Doe",
    "annual_income":900000,
    "loan_amount":500000,
    "employment_type":"Salaried"
}
```

## Response

```json
{
    "decision":"Approved",
    "confidence":0.93,
    "risk_level":"Low",
    "reason":"Stable income and acceptable debt ratio."
}
```

---

# Future Enhancements

- Retrieval-Augmented Generation (RAG)
- Vector Database Integration
- Tool Calling
- Model Context Protocol (MCP)
- Observability
- LLM Evaluation Framework
- Docker Deployment
- CI/CD Pipeline

---

# Learning Outcomes

This project helped me understand:

- Agent orchestration
- AI application architecture
- LangGraph workflows
- FastAPI development
- LLM integration
- Explainable AI
- Audit logging
- Production-oriented project design

---

# Author

**Siddhartha Subudhi**

Senior Azure Data Engineer

LinkedIn:
https://linkedin.com/in/siddhartha-subudhi

GitHub:
https://github.com/SiddharthaSubudhi
