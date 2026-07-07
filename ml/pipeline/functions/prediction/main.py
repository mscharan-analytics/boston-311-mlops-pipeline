# imports
import functions_framework
import joblib
import json
from gcsfs import GCSFileSystem
import pandas as pd
from google.cloud import secretmanager
from google.cloud import storage
import duckdb


# db setup
db = 'city_services_boston'
schema = "mlops"
db_schema = f"{db}.{schema}"

# settings
project_id = 'group2-ba882'
secret_id = 'project_key'   #<---------- this is the name of the secret you created
version_id = 'latest'
gcp_region = 'us-central1'

# instantiate the services 
sm = secretmanager.SecretManagerServiceClient()
storage_client = storage.Client()

# Build the resource name of the secret version
name = f"projects/{project_id}/secrets/{secret_id}/versions/{version_id}"

# Access the secret version
response = sm.access_secret_version(request={"name": name})
md_token = response.payload.data.decode("UTF-8")

# initiate the MotherDuck connection through an access token through
md = duckdb.connect(f'md:?motherduck_token={md_token}') 

# get the last, best model
sql = f""" 
select m.*, r.model_path
from {db_schema}.job_metrics m 
inner join {db_schema}.model_runs r on m.job_id = r.job_id
where m.metric_name = 'mape'
and r.name like '%case duration%'
order by m.metric_value asc,
m.created_at desc
limit 1
"""

results = md.sql(sql).df()
model_path = results['model_path'][0]
print(f"Getting model: {model_path}")

# load the model
with GCSFileSystem().open(model_path, 'rb') as f:
    model_pipeline = joblib.load(f)

# flatten for inclusion in the result
json_output = results.iloc[0].to_dict()
json_output['created_at'] = json_output['created_at'].isoformat()

@functions_framework.http
def task(request):
    "Make predictions for the model"

    # Parse the request data
    request_json = request.get_json(silent=True)
    if not request_json or 'data' not in request_json:
        return {'error': 'Invalid input data'}, 400

    # load the data key which is a list of dictionaries representing tabular features
    data_list = request_json.get('data')
    print(f"data: {data_list}")

    # Convert to DataFrame
    df = pd.DataFrame(data_list)
    df.fillna("", inplace=True)

    columns_of_interest = ['fire_district', 'pwd_district', 'city_council_district', 'police_district', 
                           'neighborhood', 'reason', 'type', 'on_time']

    for col in columns_of_interest:
        if col not in df.columns:
            df[col] = ""

    df = df[columns_of_interest]
    
    # Perform one-hot encoding
    df_encoded = pd.get_dummies(df, columns=columns_of_interest)

    # Ensure all features used during training are present
    expected_features = model_pipeline.feature_names_in_
    for feature in expected_features:
        if feature not in df_encoded.columns:
            df_encoded[feature] = 0

    # Reorder columns to match the training data
    df_final = df_encoded[expected_features]

    # Predict using the loaded model
    preds = model_pipeline.predict(df_final)

    # convert to a list for return
    preds_list = preds.tolist()

    return {'predictions': preds_list, 'model_info': json_output}, 200