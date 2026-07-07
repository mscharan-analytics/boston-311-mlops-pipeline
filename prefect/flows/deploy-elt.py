import os
from prefect import flow

# Configuration variables
repo_url = os.environ.get("GIT_REPO_URL", "https://github.com/mscharan-analytics/boston-311-mlops-pipeline.git")
entrypoint = os.environ.get("FLOW_ENTRYPOINT", "flows/elt.py:elt_flow")
work_pool = os.environ.get("PREFECT_WORK_POOL", "boston-311-pool")

if __name__ == "__main__":
    flow.from_source(
        source=repo_url,
        entrypoint=entrypoint,
    ).deploy(
        name="311-Service-Requests-elt",
        work_pool_name=work_pool,
        job_variables={"env": {"DEPLOY_ENV": "prod"},
                       "pip_packages": ["pandas", "requests"]},
        cron="15 0 * * *",
        tags=["prod"],
        description="The pipeline to populate the stage schema with the newest Boston 311 service requests.",
        version="1.0.0",
    )