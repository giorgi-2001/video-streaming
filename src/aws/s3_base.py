import json
import boto3
from botocore.exceptions import ClientError

from pathlib import Path


policy_path = Path(__file__).parent.joinpath("policy.json")


BUCKET_NAME = "video-bucket"


session = boto3.Session(
    aws_access_key_id="root",
    aws_secret_access_key="roottest",
    region_name="us-east-1"
)

s3 = session.client(
    "s3",
    endpoint_url="http://localhost:9000"
)


def _format_bucket_name(policy: dict, bucket_name: str):
    policy["Statement"][0]["Resource"] = policy["Statement"][0]["Resource"].format(
        bucket_name=bucket_name
    )
    return json.dumps(policy)


def setup_bucket(bucket_name: str = BUCKET_NAME, s3=s3):
    try:
        s3.head_bucket(Bucket=bucket_name)
    except ClientError:
        s3.create_bucket(Bucket=bucket_name, ACL="public-read")
        with open(policy_path) as file:
            content = json.load(file)
        policy = _format_bucket_name(content, bucket_name)
        s3.put_bucket_policy(Bucket=bucket_name, Policy=policy)
