# AI-Control Hub

A multi-tenant AI orchestration platform that intelligently routes workloads across multiple AI runtime engines while providing comprehensive data ingestion, processing, and observability capabilities.

## Architecture Overview

The AI-Control Hub implements a sophisticated multi-runtime architecture with five distinct execution environments:

- **LangGraph + Open Agent Platform**: Interactive, low-latency dialogues & tool orchestration
- **CrewAI**: Role-playing problem-solving with lean Python architecture
- **Mastra**: TypeScript-first workflows & JavaScript ecosystem integration
- **Julep**: Long-running, batch processing with declarative YAML pipelines
- **MindsDB**: Automated machine learning and predictive analytics

## Key Features

- **Multi-Tenant Architecture**: Secure tenant isolation with row-level security
- **Intelligent Workload Routing**: Meta-Supervisor with ML-driven routing decisions
- **Comprehensive Data Pipeline**: Unstructured.io + HelixDB for document processing
- **Financial Automation**: Lunar Bank + Bokio API integration for automated bookkeeping
- **Real-time Observability**: LangSmith, OpenTelemetry, Prometheus, and Grafana
- **Modern Frontend**: Next.js 14 with TypeScript, Tailwind CSS, and CopilotKit

## Project Structure

```
ai-control-hub/
├── backend/                 # Main Flask backend API
├── frontend/               # Next.js frontend application
├── runtime-engines/        # AI runtime engine implementations
│   ├── langgraph/         # LangGraph + OAP integration
│   ├── crewai/            # CrewAI runtime
│   ├── mastra/            # Mastra TypeScript runtime
│   ├── julep/             # Julep pipeline runtime
│   └── mindsdb/           # MindsDB ML integration
├── meta-supervisor/        # Intelligent workload routing
├── data-pipeline/          # Document processing & ingestion
├── integration-layer/      # External service integrations
├── monitoring/            # Observability infrastructure
├── deployment/            # Docker, Kubernetes, Helm charts
├── docs/                  # Documentation
└── scripts/               # Utility scripts
```

## Quick Start

1. **Setup Environment**
   ```bash
   ./scripts/setup.sh
   ```

2. **Start Development Environment**
   ```bash
   docker-compose up -d
   ```

3. **Run Backend**
   ```bash
   cd backend && python app.py
   ```

4. **Run Frontend**
   ```bash
   cd frontend && npm run dev
   ```

## Dependencies

See [AI-Control Hub Specification](docs/ai-control-hub-specification.md) for complete dependency matrix and version requirements.

## Implementation Roadmap

- [x] Phase 1: Foundation Infrastructure
- [x] Phase 2: Database and Authentication
- [ ] Phase 3: Data Ingestion Pipeline
- [ ] Phase 4: AI Runtime Engines
- [ ] Phase 5: Meta-Supervisor
- [ ] Phase 6: Frontend Application
- [ ] Phase 7: Integration Layer
- [ ] Phase 8: Observability
- [ ] Phase 9: Deployment
- [ ] Phase 10: Production Deployment

## License

MIT License - see LICENSE file for details.

