from .s3_base import s3, BUCKET_NAME


def upload_video(content: bytes, key: str, bucket_name: str = BUCKET_NAME, s3=s3):
    s3.put_object(Bucket=bucket_name, Body=content, Key=key, ContentType="video/*")


def s3_stream(key, byte_range, bucket_name: str = BUCKET_NAME):
    s3_obj = s3.get_object(Bucket=bucket_name, Key=key, Range=byte_range)
    for chunk in s3_obj["Body"].iter_chunks(chunk_size=1024*1024):
        yield chunk


def get_file_size(key, bucket_name: str = BUCKET_NAME):
    head = s3.head_object(Bucket=bucket_name, Key=key)
    return head["ContentLength"]
