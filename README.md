# Boston 311 Service Requests: End-to-End ELT Data Pipeline & MLOps Platform

An enterprise-ready, serverless data engineering and machine learning platform built to ingest, model, analyze, and predict Boston 311 service request response times.

This project demonstrates a modern data stack integration leveraging **Prefect** for orchestration, **Google Cloud Functions (GCF)** for serverless compute, **Google Cloud Storage (GCS)** for data lake storage, **MotherDuck (Serverless DuckDB)** as the cloud data warehouse, and **Streamlit** for the reporting and interactive AI interface.

---

## 🏗️ System Architecture

The following diagram illustrates the flow of data from the Boston City Open Data Portal through the ingestion, warehouse modeling, and machine learning pipelines to the analytics dashboard.

```mermaid
flowchart TD
    subgraph Ingestion_Pipeline [ELT Data Pipeline]
        API["Boston City Open Data Portal (API)"] -->|Extract GCF| GCS_Lake[("GCS Stage Lake (Raw JSON)")]
        GCS_Lake -->|Load GCF| MD_Raw[("MotherDuck Warehouse (Raw Schema)")]
        MD_Raw -->|Incremental Ingest| MD_Stage[("MotherDuck Warehouse (Stage Schema)")]
    end

    subgraph MLOps_Pipeline [MLOps & Model Training]
        MD_Stage -->|Unified View| CasesView["stage.cases View"]
        CasesView -->|Export View GCF| GCS_Train[("GCS ML Storage (case-duration.csv)")]
        GCS_Train -->|Trainer GCF| FitModel["Scikit-Learn RF Regressor"]
        FitModel -->|Save Artifacts| GCS_Models[("GCS Model Registry (.joblib)")]
        FitModel -->|Log Metrics & Params| MD_MLOps[("MotherDuck (mlops Schema)")]
    end

    subgraph Analytics_Interface [Streamlit Web Application]
        MD_Stage -->|Query Analytics| Streamlit["Streamlit Interactive UI"]
        MD_MLOps -->|Select Best Model| PredictionAPI["Inference Endpoint (GCF Serve)"]
        PredictionAPI -->|Predict Case Duration| Streamlit
        Streamlit -->|Text-to-SQL Prompts| VertexAI["Vertex AI (Gemini 1.5 Flash)"]
        VertexAI -->|Generate Query| Streamlit
    end
```

---

## 🚀 Key Features

1. **Serverless ELT Pipeline**: Automated pipeline extracting open data, chunking, and loading into MotherDuck with schema validation.
2. **Unified Semantic Views**: Consolidates normalized relational schemas (`requests`, `locations`, `response_time`, `status_history`, `department_assignment`) into unified analytical views.
3. **MLOps Model Registry**: Trains a Scikit-Learn Random Forest Regressor to predict case resolution times. Features automatically logged to DuckDB include:
   - **Metrics**: $R^2$, MAE, MAPE scores.
   - **Parameters**: `n_estimators`, `max_depth`, model type.
   - **Artifacts**: Model `.joblib` registered dynamically in GCS.
4. **Interactive Dashboard**:
   - **Service Visualization**: Interactive geospatial mapping of requests by neighborhood, response time line charts, and volume charts.
   - **ML Inference**: Input real-time case attributes and predict the duration of a request.
   - **311 Service Genius (Text-to-SQL)**: Leveraging Gemini 1.5 Flash to translate natural language questions into optimized DuckDB SQL queries against the active database.

---

## 🛠️ Technology Stack

- **Orchestrator**: [Prefect 3.0](https://www.prefect.io/)
- **Compute Layer**: [Google Cloud Functions (GCF Gen 2)](https://cloud.google.com/functions)
- **Data Lake Storage**: [Google Cloud Storage (GCS)](https://cloud.google.com/storage)
- **Data Warehouse**: [MotherDuck](https://motherduck.com/) / [DuckDB](https://duckdb.org/)
- **Inference & UI**: [Streamlit](https://streamlit.io/)
- **Machine Learning**: [Scikit-Learn](https://scikit-learn.org/), [Pandas](https://pandas.pydata.org/), [NumPy](https://numpy.org/)
- **GenAI / LLM**: [Vertex AI (Gemini 1.5 Flash)](https://cloud.google.com/vertex-ai)

---

## 📁 Repository Structure

```text
├── .github/workflows/          # CI/CD pipelines
├── flows/                      # Core ELT orchestration logic (Prefect flows)
├── functions/                  # Cloud Functions for ELT pipeline
│   ├── extract/                # Data extraction from Boston Open Data Portal
│   ├── load/                   # Ingestion and normalization into MotherDuck
│   └── schema-*/               # DDL setups for relational tables
├── ml/                         # Machine learning model definition
│   ├── functions/              # Cloud Functions for training/serving ML models
│   └── pipeline/               # MLOps pipelines (metadata and batch scoring)
├── prefect/                    # Orchestration deployments and setup
│   ├── flows/                  # Remote execution configurations
│   └── functions/              # View extraction tasks
├── reporting/streamlit/        # Streamlit interactive application
│   ├── app.py                  # Main Streamlit entrance
│   ├── dashboard.py            # Analytics visuals page
│   ├── prediction.py           # Real-time inference client page
│   └── llm.py                  # Natural language Text-to-SQL genius page
├── deploy-functions.sh         # Core deploy script for Cloud Functions
└── .env.example                # Template configuration parameters
```

---

## ⚙️ Configuration & Setup

### 1. Pre-requisites
- **Python 3.11** installed locally.
- Google Cloud Platform (GCP) account with Cloud Functions, Cloud Storage, and Secret Manager enabled.
- A **MotherDuck** account and API Token.

### 2. Environment Setup
Copy the template `.env.example` file and populate it with your local credentials:
```bash
cp .env.example .env
```

### 3. Local Development
Install dependencies:
```bash
pip install -r reporting/streamlit/requirements.txt
```

Run the Streamlit application:
```bash
streamlit run reporting/streamlit/app.py
```

### 4. Cloud Deployments
Deploy the serverless Cloud Functions to GCP using the unified deploy scripts (ensure you have authenticated using `gcloud auth login` first):

```bash
# Set your environment variables
export GCP_PROJECT="your-project-id"
export GCS_STAGE_BUCKET="your-staging-bucket"
export GCS_FUNCTIONS_BUCKET="your-deploy-bucket"
export SERVICE_ACCOUNT="your-sa@your-project-id.iam.gserviceaccount.com"

# Deploy ELT Cloud Functions
./deploy-functions.sh

# Deploy MLOps Cloud Functions
./ml/pipeline/deploy-functions.sh
```