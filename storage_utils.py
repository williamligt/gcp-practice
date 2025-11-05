import datetime
from google.cloud import storage
import google.auth
from google.auth.transport.requests import Request
from google.cloud import storage




def generate_presigned_url(bucket_name, blob_name, expiration=3600):

    credentials, _ = google.auth.default()   # your job’s service account
    auth_request = google.auth.transport.requests.Request()
    credentials.refresh(auth_request)


    """Generates a presigned URL for a GCS object."""
    storage_client = storage.Client(credentials=credentials)
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(blob_name)

    url = blob.generate_signed_url(
        expiration=datetime.timedelta(seconds=expiration),
        method="GET",
        credentials=google.auth.compute_engine.IDTokenCredentials(
            auth_request,
            "",
            service_account_email=credentials.service_account_email
            )
        )
    
    return url


def generate_presigned_put_url(bucket_name, blob_name, content_type=None, expiration=3600):
    """Generates a presigned PUT URL for uploading a file to GCS."""
    
    credentials, _ = google.auth.default()   # your job's service account
    auth_request = google.auth.transport.requests.Request()
    credentials.refresh(auth_request)
    
    storage_client = storage.Client(credentials=credentials)
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(blob_name)

    # Set up conditions for the signed URL if content_type is provided
    conditions = []
    if content_type:
        conditions.append(["eq", "$Content-Type", content_type])

    url = blob.generate_signed_url(
        expiration=datetime.timedelta(seconds=expiration),
        method="PUT",
        content_type=content_type,
        credentials=google.auth.compute_engine.IDTokenCredentials(
            auth_request,
            "",
            service_account_email=credentials.service_account_email
        )
    )
    
    return url