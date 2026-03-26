from __future__ import annotations

from dataclasses import dataclass

import boto3
from botocore.exceptions import ClientError, EndpointConnectionError
from django.conf import settings
from django.core.management.base import BaseCommand


@dataclass(frozen=True)
class _S3Config:
    use_s3: bool
    bucket: str
    region: str
    endpoint_url: str | None
    custom_domain: str | None
    querystring_auth: bool


class Command(BaseCommand):
    help = "Validate AWS S3 settings and bucket access for django-storages."

    def handle(self, *args, **options):
        config = _S3Config(
            use_s3=bool(getattr(settings, "USE_S3", False)),
            bucket=str(getattr(settings, "AWS_STORAGE_BUCKET_NAME", "")),
            region=str(getattr(settings, "AWS_S3_REGION_NAME", "")),
            endpoint_url=getattr(settings, "AWS_S3_ENDPOINT_URL", None),
            custom_domain=getattr(settings, "AWS_S3_CUSTOM_DOMAIN", None),
            querystring_auth=bool(getattr(settings, "AWS_QUERYSTRING_AUTH", True)),
        )

        self.stdout.write("S3 configuration:")
        self.stdout.write(f"- USE_S3: {config.use_s3}")
        self.stdout.write(f"- AWS_STORAGE_BUCKET_NAME: {config.bucket or '(empty)'}")
        self.stdout.write(f"- AWS_S3_REGION_NAME: {config.region or '(empty)'}")
        self.stdout.write(f"- AWS_S3_ENDPOINT_URL: {config.endpoint_url or '(default)'}")
        self.stdout.write(f"- AWS_S3_CUSTOM_DOMAIN: {config.custom_domain or '(empty)'}")
        self.stdout.write(f"- AWS_QUERYSTRING_AUTH: {config.querystring_auth}")

        if not config.use_s3:
            self.stdout.write("")
            self.stdout.write("DJANGO_USE_S3 is off. Set DJANGO_USE_S3=True in .env to enable S3.")
            return

        if not config.bucket:
            self.stderr.write("AWS_STORAGE_BUCKET_NAME is empty.")
            return

        session = boto3.session.Session()
        s3 = session.client(
            "s3",
            region_name=config.region or None,
            endpoint_url=config.endpoint_url or None,
        )

        self.stdout.write("")
        self.stdout.write("Checking bucket access (HeadBucket)...")
        try:
            s3.head_bucket(Bucket=config.bucket)
        except EndpointConnectionError as exc:
            self.stderr.write("- Result: FAILED (EndpointConnectionError)")
            self.stderr.write(f"- Message: {exc}")
            self.stderr.write("")
            self.stderr.write("Common fixes:")
            self.stderr.write("- Check your internet connection / VPN / firewall.")
            self.stderr.write("- If you are using a proxy, configure it for AWS/boto3.")
            self.stderr.write("- Verify AWS_S3_REGION_NAME and AWS_S3_ENDPOINT_URL.")
            return
        except ClientError as exc:
            err = exc.response.get("Error", {}) if hasattr(exc, "response") else {}
            code = err.get("Code", "Unknown")
            msg = err.get("Message", str(exc))
            region = exc.response.get("ResponseMetadata", {}).get("HTTPHeaders", {}).get(
                "x-amz-bucket-region"
            )

            self.stderr.write(f"- Result: FAILED ({code})")
            self.stderr.write(f"- Message: {msg}")
            if region:
                self.stderr.write(f"- Bucket region hint: {region}")
            self.stderr.write("")
            self.stderr.write("Common fixes:")
            self.stderr.write("- Verify the bucket name is exact (no typos/spaces).")
            self.stderr.write("- Verify your AWS credentials belong to the same AWS account as the bucket.")
            if region:
                self.stderr.write(f"- Set AWS_S3_REGION_NAME={region} in .env and restart the server.")
            return
        except Exception as exc:
            self.stderr.write("- Result: FAILED (UnexpectedError)")
            self.stderr.write(f"- Message: {exc}")
            return

        self.stdout.write("- Result: OK")
