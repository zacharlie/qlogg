# Qlogg

<div style="width:100%;margin:2rem 0;">
   <a href="/dashboard" style="display:block;width:100%;background:linear-gradient(60deg,#2563eb,#1e40af);color:#fff;font-size:1.5rem;font-weight:700;text-align:center;padding:1.25rem 0;border-radius:0.75rem;box-shadow:0 4px 24px rgba(37,99,235,0.15);transition:background 0.2s;">
      🚀 Go to Dashboard
   </a>
</div>

<img src="assets/images/logo.png" alt="Qlogg Logo" style="width:200px;display:block;margin:0 auto;" />

> AI-Powered Agentic Changelog Generator for the QGIS Project

The **Q**GIS Change**log** **G**enerator is an intelligent multi-agent system designed to automate and enhance the QGIS project changelog management process using the Google Agent Development Kit.

## Quick Access

- **[🎯 Dashboard](/dashboard)** - Access the main application interface
- **[🔧 Admin Panel](/admin)** - Administration tools (requires permissions)
- **[📖 Sign Up](/auth/register)** - Create an account
- **[🔌 API Specification](/openapi.json)** - OpenAPI Specification File
- **[📗 API Documentation (Swagger)](/openapi)** - Interactive API documentation with Swagger UI
- **[📘 API Documentation (Redoc)](/redoc)** - Interactive API documentation with Redoc
- **[📙 API Documentation (Rapidoc)](/rapidoc)** - Interactive API documentation with Rapidoc

## Overview

Qlogg is an intelligent multi-agent system designed to automate and enhance the QGIS project changelog management process using the Google Agent Development Kit.

Qlogg transforms the labor-intensive manual process of QGIS changelog maintenance into efficient, AI-driven workflows. By leveraging multi-agent AI systems, the application automates the collection, processing, and refinement of changelog entries while maintaining the quality and consistency required for the QGIS project.

## Key Features

### 🤖 Multi-Agent Automation

- **Harvesting Agents**: Automatically identify and collect relevant PRs
- **Content Processing**: Clean, format, and enhance changelog descriptions
- **Media Management**: Process and optimize images and videos
- **Quality Assurance**: Review and rank for continuous improvement

### 🔄 Intelligent Workflows

- **Bulk PR Processing**: Handle entire release cycles efficiently
- **Contextual Enhancement**: Gather additional context from QEPs and related issues
- **Automated Categorization**: Suggest appropriate changelog categories
- **Inconsistency Detection**: Identify mismatches between code and descriptions

### 🎯 Risk-Safe Operations

- **Read-Only Access**: No direct modifications to QGIS repositories
- **Recommendation Engine**: Provide suggestions rather than automatic changes
- **Human-in-the-Loop**: Maintains human oversight for critical decisions
- **Testing Environment**: Mock repositories for safe development

## Architecture

### Technology Stack

- **FastAPI**: Modern Python web framework for APIs
- **Google ADK**: Multi-agent orchestration and coordination
- **Google Cloud Run**: Serverless deployment and scaling
- **SQLite + Chroma + GCS FUSEfs**: Persistent data storage on a dynamic runtime

### System Agents

- **Triage Agent**: Review and recommend repository changes (PR and Issue labels)
- **Harvesting Agent**: Data collection from GitHub APIs and web services
- **Review Agent**: Manages human-engaged content iteration
- **Context Agent**: Gathers additional information from related sources
- **Content Agent**: Processes and enhances textual content
- **Media Agent**: Handles image and video processing
- **Release Agent**: Summarize and compare release details
- **Publication Agent**: Safer integrations by assessing disparate system states

### Use Cases

- **Release Preparation**: Automated collection of features for upcoming releases
- **History-in-the-loop**: Utilize historic data for improved consistency
- **Media Optimization**: Process and standardize changelog media assets
- **Repo Maintenance**: Reduce ecosystem burden by automating review

### Design

```mermaid
graph TB
    QLOGG[QLOGG] --> TRIAGE[Triage Agent]
    TRIAGE --> CHANGE[Recommendations]
    QLOGG --> HARV[Harvesting Agent]
    QLOGG --> REV[Review Agent]
    REV --> CONT[Content Agent]
    CONT --> CTX[Context Agent]
    CONT --> MED[Media Agent]
    QLOGG --> REL[Release Agent]
    REL --> PUB[Publication Agent]

    subgraph DS[Data Sources]
        GH[GitHub API]
        QGIS[QGIS Platforms]
    end

    CTX --> HARV
    HARV --> DS
    CHANGE --> PUB

    FILE[Files]
    PUB --> CL[Changelog Website]
    QLOGG --> DB[(SQLite)]
    subgraph RUN[Cloud Run]
        QLOGG
        TRIAGE
        CHANGE
        HARV
        CTX
        CONT
        MED
        REV
        REL
        PUB
        DB
        subgraph FUSE[GCS FUSE]
            DB
            FILE
        end
        classDef fuseStyle text-align: left,stroke:#555,stroke-width:4px,stroke-dasharray: 8 4;
        class FUSE fuseStyle;
        style FUSE text-align:left
    end
    classDef runStyle stroke:#555,stroke-width:4px,stroke-dasharray: 8 4;
    class RUN runStyle;
```

## Development

Development tasks are primarily managed through [task](https://taskfile.dev)

### Quick Start Commands

```bash
# View all available tasks
task list

# Install dependencies
task install

# Start development server
task dev

# Test beacon agent
task agent:beacon

# Check application health
task health
```

### Demo Users (Development)

For development and testing, the following demo users are pre-configured:

| Username | Email              | Password    | Role     | Description           |
| -------- | ------------------ | ----------- | -------- | --------------------- |
| admin    | admin@qlogg.dev    | admin123    | Admin    | Full system access    |
| reviewer | reviewer@qlogg.dev | reviewer123 | Reviewer | Content review access |
| demo     | demo@qlogg.dev     | demo123     | User     | Standard user access  |
