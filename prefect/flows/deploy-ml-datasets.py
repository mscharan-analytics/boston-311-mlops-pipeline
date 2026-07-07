import os
from prefect import flow

# Configuration variables
repo_url = os.environ.get("GIT_REPO_URL", "https://github.com/mscharan-analytics/boston-311-mlops-pipeline.git")
entrypoint = os.environ.get("FLOW_ENTRYPOINT", "prefect/flows/ml-views.py:ml_datasets")
work_pool = os.environ.get("PREFECT_WORK_POOL", "boston-311-pool")

if __name__ == "__main__":
    flow.from_source(
        source=repo_url,
        entrypoint=entrypoint,
    ).deploy(
        name="ml_datasets",
        work_pool_name=work_pool,
        job_variables={"env": {"DEPLOY_ENV": "prod"},
                       "pip_packages": ["pandas", "requests"]},
        cron="20 0 * * *",
        tags=["prod"],
        description="The pipeline to create ML datasets off of the staged data.",
        version="1.0.0",
    )