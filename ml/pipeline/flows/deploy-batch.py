import os
from prefect import flow
from prefect.events import DeploymentEventTrigger

# Configuration variables
repo_url = os.environ.get("GIT_REPO_URL", "https://github.com/mscharan-analytics/boston-311-mlops-pipeline.git")
entrypoint = os.environ.get("FLOW_ENTRYPOINT", "ml/pipeline/flows/score-records.py:batch_flow")
work_pool = os.environ.get("PREFECT_WORK_POOL", "boston-311-pool")

if __name__ == "__main__":
    flow.from_source(
        source=repo_url,
        entrypoint=entrypoint,
    ).deploy(
        name="mlops-batch-predict",
        work_pool_name=work_pool,
        job_variables={"env": {"DEPLOY_ENV": "prod"},
                       "pip_packages": ["pandas", "requests"]},
        tags=["prod"],
        description="Pipeline to train a model and log metrics and parameters for a training job",
        version="1.0.0",
        triggers=[
            DeploymentEventTrigger(
                expect={"prefect.flow-run.Completed"},
                match_related={"prefect.resource.name": "mlops-train-model"}
            )
        ]
    )