from google.cloud import storage

def upload_to_gcs(bucket_name, source_file_name, destination_blob_name):
    print(f"Uploading file {source_file_name} to {destination_blob_name} in bucket {bucket_name}...")
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(destination_blob_name)
    blob.upload_from_filename(source_file_name)
    blob.make_public()
    print(f"File {source_file_name} uploaded to {destination_blob_name}.")
    return blob.public_url
