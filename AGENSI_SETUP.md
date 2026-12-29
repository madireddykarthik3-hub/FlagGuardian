# Agensi package setup — FlagGuardian

This package contains the FlagGuardian application source, the root-level `SKILL.md`, and these setup instructions.

## What it does

FlagGuardian is a Flask-based demonstration of an AI-assisted release-safety workflow. It compares simulated stable and experimental checkout traffic, asks Google Gemini to analyze the supplied metrics, requires a developer decision, uses the Flagsmith Management API to disable the `new_checkout` flag when approved, and checks recovery using fresh simulated requests.

**Important:** This is a local prototype. It does not process real payments and its current checkout metrics are simulated, not production telemetry.

## Requirements

- Python 3.10 or newer (use a currently supported Python version compatible with the pinned dependencies).
- A Flagsmith development environment with a feature flag named `new_checkout`.
- A Flagsmith environment SDK key.
- A Flagsmith Management API key with permission to update the intended feature state.
- A Google Gemini API key and a model identifier available to that account.

## Windows PowerShell setup

1. Extract the ZIP archive.
2. Open PowerShell in the extracted `FlagGuardian-agensi-package` folder.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. Copy the example environment file:

   ```powershell
   Copy-Item .env.example .env
   ```

6. Edit `.env` locally and set:

   ```dotenv
   FLAGSMITH_ENVIRONMENT_KEY=your_flagsmith_environment_sdk_key
   FLAGSMITH_MANAGEMENT_KEY=your_flagsmith_management_api_key
   GEMINI_API_KEY=your_google_gemini_api_key
   GEMINI_MODEL=your_available_gemini_model
   ```

   Do not commit `.env` or share its values.

7. In Flagsmith, use a dedicated development environment and create a boolean feature flag named exactly `new_checkout`. Configure its initial state for the demonstration.
8. Start the app:

   ```powershell
   python app.py
   ```

9. Open the dashboard at http://127.0.0.1:5000/ and the demo store at http://127.0.0.1:5000/shop.

## Demonstration flow

1. Generate simulated traffic from the dashboard.
2. Confirm that both stable and experimental versions have at least 20 requests.
3. Review the feature status and performance comparison.
4. Run AI incident analysis.
5. Read the recommendation and evidence.
6. Approve or reject the proposed rollback yourself. Approval changes the Flagsmith flag.
7. If rollback is approved and verified, review the recovery test and incident history.

## Safety and operational notes

- Use a development Flagsmith environment, never a production environment, for the demo.
- The app's approval identifier is short-lived and single-use, but the prototype is not a complete production authorization system.
- The Flask development server is started with debug mode in the current source. Do not expose it to the public internet or deploy it as-is.
- Review the Flagsmith API endpoint and permissions against the current Flagsmith API documentation before using the rollback integration. The source uses a versioned management endpoint that may change.
- The current test scripts include live service calls; run them only when you have deliberately configured test credentials and understand their effects.
- The application uses a local SQLite database file generated at runtime. Back it up if you need to preserve demo history.
- Never treat simulated latency/error rates as production service-level indicators.

## Package contents

- `SKILL.md` — agent skill instructions and safety policy.
- `AGENSI_SETUP.md` — installation, configuration, and demo workflow.
- `README.md` — project overview and architecture.
- Python application modules, tests, HTML templates, CSS, JavaScript, requirements, and `.env.example`.

## Source repository

https://github.com/madireddykarthik3-hub/FlagGuardian
