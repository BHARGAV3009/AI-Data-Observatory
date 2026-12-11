# AI Data Observatory (AIDO)

AIDO is a portfolio project for CSV data profiling and observability. The current working slice lets a user create an account, upload a CSV, persist its profile, inspect data-quality checks, explore a preview, and download a JSON report.

## Current state

Implemented in this repository:

- React/Vite application shell and protected routes.
- Express API with MongoDB persistence, account registration/login, and HTTP-only signed session cookies.
- CSV upload (10 MB limit), schema validation, preview, inferred column types, missing-cell checks, exact duplicate-row checks, dashboard summary, and JSON report.
- Explainable deterministic data-quality findings and per-dataset Isolation Forest scans through the Python worker.
- Local natural-language questions about saved row/column counts, missing values, duplicates, and numeric summaries; dataset contents are not sent to a remote model.
- A simple linear-trend forecast with a chronological holdout MAE compared against a last-value baseline; saved scan and forecast runs are persisted in MongoDB.
- A Fraud Detection page connected to the AIDO-ML HistGradientBoosting service. It scores compatible `V1`–`V28`/`Amount` CSV data, ignores `Time` and `Class` during inference, and saves flagged row numbers and uncalibrated model scores for review.
- Profile settings for the signed-in account.
- The `AIDO-ML` subproject trains and serves a supervised fraud-review model. In direct local development, the API calls it at `127.0.0.1:8001` and persists owner-scoped review summaries.

Generative natural-language assistance, production model registry/monitoring, and production deployment are not implemented. The fraud classifier is trained on one historical Kaggle dataset and is not a general-purpose detector for arbitrary financial data. The forecast is an exploratory linear baseline, not a validated business forecast. Structural profiling does not establish business accuracy or validity.

## Run locally without Docker

Run the API, web app, and AIDO-ML service directly in separate PowerShell windows. You need Node.js 20.19+ (or 22.12+), Python, and a reachable MongoDB database. For an entirely local stack, install [MongoDB Community Server for Windows](https://www.mongodb.com/docs/manual/tutorial/install-mongodb-on-windows/) as a Windows service; alternatively, use an Atlas URI whose network access list allows this computer. The app services themselves run on your computer. The `AIDO-ML` subproject and its trained artifact are required for fraud detection.

### 1. Configure the API

From the AIDO repository root, install/start the native MongoDB service. Create `server/.env.local` if needed, set a JWT secret of at least 32 characters, and use `MONGO_URI=mongodb://127.0.0.1:27017/aido`. This local override takes precedence over `server/.env`, preserving any existing Atlas settings there. The current Atlas URI is not reachable from this machine until its IP is allowed in Atlas.

```powershell
if (-not (Test-Path server/.env.local)) { Copy-Item server/.env.example server/.env.local }
```

The Windows `ML_PYTHON` setting points to the AIDO-ML virtual environment for anomaly scans. Set up that environment if necessary (run this from the AIDO repository root):

```powershell
cd .\AIDO-ML
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -r service-requirements.txt
```

Make sure `AIDO-ML/artifacts/fraud_model.joblib` exists. If it does not, provide the private Kaggle dataset at `AIDO-ML/data/creditcard.csv` and run `python train_model.py` from AIDO-ML.

### 2. Start AIDO-ML

In one PowerShell window, starting from the AIDO repository root:

```powershell
cd .\AIDO-ML
New-Item -ItemType Directory -Force ..\server\uploads | Out-Null
$env:AIDO_UPLOADS_DIR = (Resolve-Path ..\server\uploads).Path
.\.venv\Scripts\Activate.ps1
uvicorn service.app:app --host 127.0.0.1 --port 8001
```

### 3. Start the API

In another window:

```powershell
cd .\server
npm install
node server.js
```

Check `http://localhost:5000/api/health`; it should return `status: ok` when MongoDB is reachable.

### 4. Start the web app

In a third window:

```powershell
cd .\client
npm install
npm run dev
```

Open `http://localhost:5173`. Vite forwards `/api` requests to the local API. Keep all three app terminals running. Without AIDO-ML, other pages work, but fraud detection reports that its model service is unavailable.

## Optional Docker setup

Requirements for the optional container stack: Docker Desktop with Compose. Before first startup, train the fraud model from the private Kaggle file as shown below. The Compose stack is intended for local evaluation; production still needs HTTPS termination, managed credentials, private storage, and operational controls.

### Run the full application in containers

From the repository root, create a local environment file, replace the placeholder with a random secret of at least 32 characters, then build and start the stack:

```powershell
Copy-Item .env.example .env
# Edit .env and set JWT_SECRET to a unique random value of at least 32 characters.
cd .\AIDO-ML
python -m pip install -r service-requirements.txt
python train_model.py
cd ..
docker compose up --build
```

Open `http://localhost:8080`. The web container serves the React app and proxies `/api` to Express. The internal AIDO-ML service loads the artifact from `AIDO-ML/artifacts`; MongoDB and uploaded CSVs use named Docker volumes. The ML service is not published on a host port. The database port is bound to localhost for local development. Stop the stack with `docker compose down`; data volumes are retained. Remove them only when you intend to erase local data: `docker compose down -v`.

For a dataset large enough to exercise forecasting and anomaly scans, upload [`examples/forecast_anomaly_demo.csv`](examples/forecast_anomaly_demo.csv). It contains 24 monthly records, numeric measures, and one intentionally extreme month for exploratory outlier review.

For a fraud-scoring workflow demo, upload [`examples/fraud_detection_dummy.csv`](examples/fraud_detection_dummy.csv). It contains 100 fictional rows with the model's required features and 20 deliberately extreme synthetic rows. It is schema/integration test data, not representative transaction data or model-performance evidence. Regenerate it with `python examples/generate_fraud_detection_dummy.py`.

The local container stack has been built and smoke-tested, including the MongoDB-backed application workflow. This setup is for local evaluation; it does not include production deployment or operations.

### Fraud model integration

The Fraud Detection page calls the separate AIDO-ML service after the API confirms dataset ownership. Upload only a CSV with the trained model's required `V1`–`V28` and `Amount` features; an optional `Time` column and any `Class` label are excluded from scoring. Blank/non-numeric features are rejected and each scan is limited to 20,000 rows. Saved scans contain only summary metrics and flagged row numbers/scores. Scores are not calibrated probabilities and flags are review candidates, not fraud decisions.

## API outline

| Method | Route | Purpose |
|---|---|---|
| `GET` | `/api/health` | API and database readiness |
| `POST` | `/api/auth/register` | Create account and session |
| `POST` | `/api/auth/login` | Sign in |
| `POST` | `/api/auth/logout` | Clear session |
| `GET` | `/api/auth/me` | Restore current session |
| `PATCH` | `/api/auth/me` | Update profile name |
| `POST` | `/api/datasets` | Upload `text/csv` with `X-File-Name` header |
| `GET` | `/api/datasets` | List the signed-in user's datasets |
| `GET` | `/api/datasets/:id` | Read one dataset profile and preview |
| `GET` | `/api/datasets/:id/report` | Read its JSON report |
| `POST` | `/api/datasets/:id/questions` | Answer supported profile/statistic questions locally |
| `POST` | `/api/datasets/:id/anomalies` | Run and persist an exploratory Isolation Forest scan |
| `GET` | `/api/datasets/:id/anomalies` | Read saved scans for a dataset |
| `POST` | `/api/datasets/:id/forecasts` | Fit a trend on a CSV time series, report holdout MAE, persist forecast |
| `GET` | `/api/datasets/:id/forecasts` | Read saved forecasts for a dataset |
| `POST` | `/api/datasets/:id/fraud-scans` | Score an owned compatible CSV through the AIDO-ML service and save a review summary |
| `GET` | `/api/datasets/:id/fraud-scans` | Read saved fraud review scans for a dataset |
| `GET` | `/api/ml/fraud/status` | Read authenticated AIDO-ML service readiness and required features |
| `GET` | `/api/datasets/dashboard/summary` | Dashboard metrics |

Uploaded CSV files are stored under `server/uploads`; dataset metadata and profiles are stored in MongoDB. The local uploads directory is ignored by Git. Production should move file storage to private object storage, add upload scanning/retention controls, enforce TLS, and use managed secrets/database credentials.

## Checks

```powershell
cd server
npm test
cd ..\client
npm run lint
npm run build
```

For the complete local verification sequence (API tests, client lint/build, AIDO-ML unit tests, compile checks, and Compose validation), run `.\scripts\verify-local.ps1` from the repository root. It uses the AIDO-ML virtual environment under this repository. To produce the chronological fraud evaluation report, run `python evaluate_temporal.py` from `AIDO-ML`; the private Kaggle dataset must be present in `AIDO-ML\data\creditcard.csv`.

With the Docker stack running, `.\scripts\smoke-fraud.ps1` exercises model readiness, account registration, synthetic fixture upload, fraud scoring, saved history, and cross-account denial through the web/API. It creates two local test accounts and leaves their test dataset and scan record in MongoDB.

The integrated AIDO-ML subproject uses its own `.venv`; see `AIDO-ML/README.md` for the fraud experiment and verification commands.
