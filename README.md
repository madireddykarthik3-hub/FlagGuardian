
# 🛡️ FlagGuardian

### Release smarter. Fail safer.

An AI-powered release safety agent that detects faulty
feature releases, recommends corrective actions, executes
human-approved rollbacks through Flagsmith, and verifies
application recovery.

## 🏆 Hackathon

- Event: Toggle Wars
- Track 2: AI Agents and Feature Flags
- Feature Management: Flagsmith
- Artificial Intelligence: Google Gemini

## Problem Statement

Modern software applications frequently release new
features to improve user experience. However, faulty
releases can cause increased error rates, slow response
times, failed transactions and customer dissatisfaction.

Developers often need to manually investigate these
issues and disable problematic features.

FlagGuardian simplifies this process through AI-assisted
incident analysis, human-approved rollbacks and automated
recovery verification.

## Our Solution

FlagGuardian combines performance monitoring, artificial
intelligence and feature flag management into a single
developer dashboard.

It identifies performance degradation, explains potential
issues using Gemini AI, and allows developers to safely
disable problematic features through Flagsmith.

## Key Features

- Live performance monitoring
- Real-time Flagsmith feature status
- Simulated customer traffic generation
- Stable and experimental checkout comparison
- Rule-based incident detection
- Gemini-powered incident analysis
- Human approval and rejection workflow
- Real feature flag rollback through Flagsmith
- Automatic recovery verification
- Before-and-after performance comparison
- Persistent SQLite storage
- Permanent incident history
- Responsive developer dashboard

## System Architecture

```mermaid
flowchart TD
    A[Demo Shopping Application] --> B[Performance Monitor]
    B --> C[SQLite Database]
    C --> D[Incident Detection]
    D --> E[Gemini AI Agent]
    E --> F[Human Approval]
    F -->|Approve| G[Flagsmith Management API]
    F -->|Reject| H[Record Decision]
    G --> I[Disable Feature Flag]
    I --> J[Recovery Verification]
    J --> C
    J --> K[Recovery Report]
```

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Artificial Intelligence | Google Gemini |
| Feature Management | Flagsmith |
| Database | SQLite |
| Version Control | Git and GitHub |

## Flagsmith Integration

Flagsmith is the core feature management component
of FlagGuardian.

The application uses a feature flag named
`new_checkout` to control the checkout system.

- Flag OFF: Stable checkout
- Flag ON: Experimental checkout

The Flagsmith Python SDK retrieves the live flag status.

After human approval, the Flagsmith Management API
disables the faulty feature.

FlagGuardian verifies the updated flag status before
starting recovery tests.

## How It Works

1. Generate traffic using the stable checkout.
2. Enable the experimental checkout in Flagsmith.
3. Generate additional simulated customer traffic.
4. Monitor error rates and response times.
5. Detect abnormal performance.
6. Analyse the incident using Gemini AI.
7. Request human approval for rollback.
8. Disable the feature through Flagsmith.
9. Generate 50 fresh recovery test requests.
10. Compare performance before and after rollback.
11. Record the results in SQLite.

## Project Structure

```text
FlagGuardian/
├── app.py
├── ai_agent.py
├── database.py
├── flagsmith_service.py
├── monitor.py
├── simulator.py
├── test_management.py
├── test_rollback.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── static/
│   ├── dashboard.css
│   ├── dashboard.js
│   ├── style.css
│   └── script.js
└── templates/
    ├── dashboard.html
    └── shop.html
```

## Installation

### 1. Clone the repository

Clone this repository using its GitHub URL.

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure Flagsmith

- Create a Flagsmith project.
- Select a dedicated development environment.
- Create a feature flag called `new_checkout`.
- Obtain the environment SDK key.
- Create a management API key with appropriate permissions.

### 6. Configure environment variables

Create a `.env` file using `.env.example` as a reference.

```env
FLAGSMITH_ENVIRONMENT_KEY=your_environment_key
FLAGSMITH_MANAGEMENT_KEY=your_management_key
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_supported_gemini_model
```

Never commit actual API keys to GitHub.

### 7. Run the application

```bash
python app.py
```

Open the developer dashboard:

http://127.0.0.1:5000/

Open the demo shopping application:

http://127.0.0.1:5000/shop

## API Endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| /api/flag-status | GET | Live feature flag status |
| /api/metrics | GET | Performance statistics |
| /api/checkout | POST | Simulated checkout |
| /api/simulate | POST | Generate simulated traffic |
| /api/analyze | POST | AI incident analysis |
| /api/decision | POST | Approve or reject rollback |
| /api/incidents | GET | Incident history |

## Safety Mechanisms

- Human approval before feature changes
- Single-use approval identifiers
- Approval expiration
- Server-side risk threshold validation
- Feature status verification
- Post-rollback recovery testing
- Private API credentials stored on the backend

## Demonstration Environment

FlagGuardian uses simulated checkout traffic to
demonstrate release failures and recovery.

Checkout failure probabilities and processing delays
are intentionally configured for demonstration.

Performance metrics are calculated from the observed
simulated checkout outcomes.

No real customer payments are processed.

This is a local hackathon prototype, not a
production-ready monitoring or release management system.

## Future Scope

- Integration with real production monitoring platforms
- Support for multiple applications and feature flags
- Role-based access control
- Slack and email incident notifications
- Gradual feature rollouts
- Advanced anomaly detection
- Automated incident report generation

## Demo Video

Demo video link will be added before submission.

## Conclusion

FlagGuardian demonstrates how artificial intelligence
and feature flag management can work together to make
software releases safer and more reliable.

By combining incident detection, AI analysis,
human approval and recovery verification, FlagGuardian
provides a complete release safety workflow.

---

Built for Toggle Wars Hackathon.

**FlagGuardian — Release smarter. Fail safer.**
