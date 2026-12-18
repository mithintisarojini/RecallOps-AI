# RecallOps AI – Self-Learning Incident Response Agent

**An AI-powered incident response system that remembers past incidents, learns from verified resolutions, and provides context-aware troubleshooting recommendations.**

## Problem Statement

IT operations teams frequently encounter recurring system failures, application errors, network issues, and infrastructure incidents. Traditional troubleshooting systems often treat every incident independently, resulting in repeated investigations, ineffective solutions, and increased resolution time.

RecallOps AI addresses this problem by combining large language models with persistent agent memory, enabling historical operational knowledge to be reused during future incident investigations.

## Proposed Solution

RecallOps AI is an intelligent incident response assistant powered by Hindsight and Groq. It retrieves relevant historical experiences, analyzes new incidents, recommends troubleshooting steps, and learns from verified resolution feedback.

Unlike conventional stateless AI assistants, RecallOps AI maintains persistent memory across incident investigations.

## Key Features

- **Incident Management:** Create, track, analyze, and manage technical incidents.
- **AI Incident Analysis:** Generate possible root causes, severity classifications, troubleshooting recommendations, and preventive measures.
- **Persistent Agent Memory:** Retrieve relevant historical incident experiences using Hindsight.
- **Continuous Learning:** Retain verified successful resolutions and failed troubleshooting attempts.
- **Memory Bank:** Explore historical knowledge and memory operations.
- **Memory Impact Lab:** Compare AI responses with and without historical memory using the same model.
- **Learned Insights:** Discover recurring operational patterns using Hindsight Reflect.
- **Interactive Dashboard:** Monitor incident statistics, resolution status, and verified memories.
- **Human Verification:** Require verified resolution feedback before retaining new incident experiences.

## System Architecture

```text
                 User Incident Input
                         |
                         v
                 React Web Dashboard
                         |
                         v
                  FastAPI Backend
                    /         \
                   v           v
              SQLite DB    Hindsight Recall
                               |
                               v
                         Groq LLM Analysis
                               |
                               v
                       Incident Recommendations
                               |
                               v
                       Resolution Feedback
                               |
                               v
                       Human Verification
                               |
                               v
                        Hindsight Retain
                               |
                               v
                       Persistent Memory
                               |
                               v
                        Future Incidents
```

Hindsight Reflect additionally generates insights from accumulated historical experiences.

## Technology Stack

| Technology | Purpose |
|---|---|
| React.js | Interactive frontend |
| Vite | Frontend development and build |
| CSS | Responsive dashboard design |
| Python | Backend and agent logic |
| FastAPI | REST API development |
| SQLite | Local incident and feedback storage |
| Hindsight | Persistent agent memory |
| Groq | AI-powered incident analysis |
| GPT-OSS 20B | Language model for reasoning |
| Recharts | Dashboard visualizations |
| Axios | Frontend-backend communication |
| Lucide React | Interface icons |
| Band AI Desktop | AI-assisted development and code review |
| OpenAI Codex | Source code review and improvement proposals |

## Hindsight Integration

Hindsight is the core memory component of RecallOps AI.

### Retain

Stores verified incident experiences, including:

- Incident details
- Actual root cause
- Successful resolution
- Failed troubleshooting attempts
- Resolution outcome

Unverified feedback is not retained as confirmed operational knowledge.

### Recall

Retrieves relevant historical experiences based on the current incident's title, service, environment, error logs, and description.

Retrieved memories are provided to the Groq language model to generate context-aware recommendations.

### Reflect

Analyzes accumulated memories to identify:

- Recurring incident patterns
- Common root causes
- Effective troubleshooting strategies
- Frequently unsuccessful actions
- Preventive maintenance recommendations

## Application Modules

1. Dashboard
2. New Incident
3. AI Analysis
4. Incident History
5. Memory Bank
6. Resolution Feedback
7. Memory Impact Lab
8. Learned Insights

## Project Structure

```text
RecallOps-AI/
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── schemas.py
│   ├── incident_agent.py
│   ├── hindsight_service.py
│   ├── groq_service.py
│   ├── seed_data.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── api.js
│   │   └── index.css
│   ├── package.json
│   └── index.html
├── datasets/
│   └── incidents.json
├── docs/
├── tests/
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.11
- Node.js and npm
- Git
- Hindsight Cloud account and API key
- Groq API key

### 1. Backend Setup

Open PowerShell in the project directory.

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 2. Environment Configuration

Create a `.env` file inside the backend directory.

```env
HINDSIGHT_API_KEY=your_hindsight_api_key
HINDSIGHT_BANK_ID=recallops-ai
HINDSIGHT_BASE_URL=https://api.hindsight.ai
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
```

Create the corresponding memory bank in Hindsight before using memory operations.

Never commit actual API keys or the `.env` file to GitHub.

### 3. Start Backend

```powershell
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Backend: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

### 4. Frontend Setup

Open a separate terminal from the project root.

```powershell
cd frontend
npm install
npm run dev
```

Application: http://localhost:5173

### 5. Load Synthetic Dataset

For a fresh, isolated demonstration database and Hindsight bank only, run the following command from a separate activated backend terminal while the backend server is running:

```powershell
python seed_data.py
```

Do not run the seeder against real operational records or an existing demonstration containing older unmarked seed records.

The seeder includes conflict-detection safeguards. These changes have received syntax checking but require additional functional regression testing.

### 6. Build Frontend

```powershell
cd frontend
npm run build
```

Restart the backend after building the frontend. The backend can serve the generated frontend distribution when available.

## Synthetic Incident Dataset

The demonstration dataset contains eight incident scenarios:

| Incident | Example Root Cause |
|---|---|
| Database connection pool exhaustion | Unclosed database connections |
| Redis cache memory exhaustion | Cache keys without expiration |
| API gateway timeout | Slow database queries |
| Authentication failure | Incorrect token refresh mechanism |
| Application memory leak | Unbounded object retention |
| Disk storage exhaustion | Missing log rotation |
| Message queue backlog | Insufficient consumer capacity |
| DNS resolution failure | Incorrect DNS resolver configuration |

All dataset incidents are synthetic and intended for demonstration purposes.

## Memory Impact Lab Results

The following results were observed during a live synthetic demonstration involving Redis cache memory exhaustion.

| Evaluation Metric | Without Hindsight | With Hindsight |
|---|---:|---:|
| Response time | 3.02 seconds | 4.83 seconds |
| Retrieved historical memory entries | 0 | 63 |
| Possible root causes | 5 | 4 |
| Recommended steps | 7 | 8 |
| Historical evidence cited | 0 | 2 |
| Severity | High | High |
| Previous successful fix recalled | No | Yes |
| Previous failed attempt recalled | No | Yes |

### Observed Benefits

The memory-enabled agent retrieved a historical Redis incident and identified:

- Cache keys without expiration policies as a previous root cause.
- TTL configuration and cache eviction policies as successful historical fixes.
- Increasing memory without addressing the underlying issue as an unsuccessful historical attempt.

The memory-enabled response provided historical evidence and more context-aware recommendations, with an additional response latency of 1.81 seconds in this run.

### Evaluation Limitations

These results represent a single synthetic comparison involving a previously represented incident family, not an independent accuracy benchmark.

The 63 retrieved memory entries include repeated and potentially unrelated facts; they do not represent 63 unique incidents.

The current evaluation safeguard prevents new comparisons after feedback or resolution for the selected incident. It does not eliminate every possible form of evaluation leakage.

## Band AI Desktop Integration

Band AI Desktop was used with OpenAI Codex to conduct a structured source code review.

The review identified issues involving:

- Incident selection and stale feedback
- Synthetic dataset seeding conflicts
- Evaluation leakage
- Security and privacy
- Memory synchronization reliability
- Documentation and reproducibility

Based on the review, targeted improvements were implemented for incident selection, synthetic dataset conflict detection, and evaluation safeguards.

The incident selection and evaluation safeguards were manually tested through the application.

## Security and Privacy

RecallOps AI is currently a local demonstration prototype.

Implemented safeguards include:

- Human verification before retaining resolution feedback
- Environment-based API credential configuration
- Parameterized database queries
- Incident selection state clearing
- Synthetic dataset conflict checks
- Evaluation restrictions after incident resolution or feedback

Current limitations include:

- No production-grade authentication or authorization
- No automated sensitive-log redaction
- External processing of incident information by configured AI services
- Potential synchronization differences between local and remote memory
- Incomplete automated regression testing

Only synthetic, non-sensitive data should be used with this prototype. AI-generated recommendations require human review before operational execution.

## Future Enhancements

- Role-based authentication and authorization
- Automated sensitive-data redaction
- Integration with monitoring and incident management platforms
- Improved memory relevance filtering and deduplication
- Automated incident detection
- Multi-agent incident investigation
- Independent evaluation using held-out incident scenarios
- Improved memory synchronization and retry handling
- Production-ready deployment

## Project Vision

RecallOps AI demonstrates how persistent agent memory can transform incident response from isolated troubleshooting into a continuous learning workflow.

By remembering historical successes and failures, the system helps operational teams reuse knowledge and make more informed troubleshooting decisions.

## References

- Hindsight GitHub: https://github.com/vectorize-io/hindsight
- Hindsight Documentation: https://hindsight.vectorize.io/
- Agent Memory: https://vectorize.io/what-is-agent-memory
- Groq: https://groq.com/
- Band AI: https://www.band.ai/
- FastAPI: https://fastapi.tiangolo.com/
- React: https://react.dev/

---

**RecallOps AI — Remember the past. Resolve the present. Learn for the future.**