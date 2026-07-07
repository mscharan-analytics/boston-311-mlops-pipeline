# this pipeline will trigger a single function whose task is to score new records
# think of this as offline bulk prediction

import os
import functions_framework
from google.cloud import secretmanager
import duckdb
import requests
import json
import pandas as pd

# settings
project_id = os.environ.get('GCP_PROJECT', 'group2-ba882')
secret_id = os.environ.get('SECRET_ID', 'project_key')
version_id = os.environ.get('SECRET_VERSION', 'latest')

# db setup
db = os.environ.get('DB_NAME', 'city_services_boston')
schema = "ml"
db_schema = f"{db}.{schema}"

# prediction service url
EP = os.environ.get("PREDICTION_SERVICE_URL", "https://us-central1-group2-ba882.cloudfunctions.net/mlops-caseduration-prediction")


@functions_framework.http
def task(request):

    # instantiate the services 
    sm = secretmanager.SecretManagerServiceClient()

    # Build the resource name of the secret version
    name = f"projects/{project_id}/secrets/{secret_id}/versions/{version_id}"

    # Access the secret version
    response = sm.access_secret_version(request={"name": name})
    md_token = response.payload.data.decode("UTF-8")

    # initiate the MotherDuck connection through an access token through
    md = duckdb.connect(f'md:?motherduck_token={md_token}') 

    # create the table for the predictions
    # this table is model specific
    raw_tbl_name = f"{db_schema}.caseduration_predictions"
    raw_tbl_sql = f"""
    CREATE TABLE IF NOT EXISTS {raw_tbl_name} (
        case_enquiry_id VARCHAR PRIMARY KEY
        ,predicted_duration_hours FLOAT
        ,job_id VARCHAR
        ,created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """
    md.sql(raw_tbl_sql)

    # get the records from the cases view that haven't been scored yet
    # stage.cases is a view that joins all staging tables to fetch both features and IDs
    sql = f""" 
    SELECT 
        case_id AS case_enquiry_id,
        fire_district,
        pwd_district,
        city_council_district,
        police_district,
        neighborhood,
        reason,
        type,
        on_time
    FROM {db}.stage.cases 
    WHERE case_id NOT IN (SELECT case_enquiry_id FROM {raw_tbl_name})
    LIMIT 1000;
    """
    df = md.sql(sql).df()

    if len(df) > 0:
        # Fill missing values to avoid serialization issues
        df_features = df.fillna("")

        # Convert to list of dictionaries containing features for prediction
        data_records = df_features.to_dict(orient='records')
        payload = {'data': data_records}

        # score the records
        resp = requests.post(EP, json=payload)
        resp.raise_for_status()

        # predictions
        preds = resp.json().get("predictions")
        model_info = resp.json().get('model_info', {})
        model_job_id = model_info.get('job_id', 'unknown')

        # create the records
        df['predicted_duration_hours'] = preds 
        df['created_at'] = pd.Timestamp.now()
        df['job_id'] = model_job_id

        # scored records for insert
        scored = df[['case_enquiry_id', 'predicted_duration_hours', 'job_id', 'created_at']]

        # insert into the table
        sql = f"INSERT INTO {raw_tbl_name} SELECT case_enquiry_id, predicted_duration_hours, job_id, created_at FROM scored"
        print(sql)
        md.sql(sql)

        # return
        return {'num_records': len(preds), 'model_job_id': model_job_id}, 200
    
    else:

        return {'num_records': 0}, 200