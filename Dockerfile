# Bookworm avoids unstable Debian mirrors that can fail OpenPGP checks during builds.
# Pull from AWS Public ECR mirror of Docker Official Images to avoid Docker Hub CDN TLS issues
# (e.g. x509: certificate has expired or is not yet valid on *.r2.cloudflarestorage.com).
FROM public.ecr.aws/docker/library/python:3.11-slim-bookworm

WORKDIR /app

COPY app.py .

EXPOSE 8080

CMD ["python", "app.py"]
