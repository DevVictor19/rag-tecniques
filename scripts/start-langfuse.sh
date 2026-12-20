#!/bin/bash

set -e

if [ ! -d langfuse ]; then
    git clone https://github.com/langfuse/langfuse.git
fi

cd langfuse

if [ ! -f .env ]; then
    if ! command -v openssl >/dev/null 2>&1; then
        echo "Error: openssl is required"
        exit 1
    fi

    PG=$(openssl rand -hex 16)
    MINIO=$(openssl rand -hex 16)

    cat > .env <<EOF
NEXTAUTH_URL=http://localhost:3000
DATABASE_URL=postgresql://postgres:${PG}@postgres:5432/postgres
POSTGRES_PASSWORD=${PG}
SALT=$(openssl rand -hex 16)
ENCRYPTION_KEY=$(openssl rand -hex 32)
NEXTAUTH_SECRET=$(openssl rand -hex 32)
CLICKHOUSE_PASSWORD=$(openssl rand -hex 16)
REDIS_AUTH=$(openssl rand -hex 16)
MINIO_ROOT_PASSWORD=${MINIO}
LANGFUSE_S3_EVENT_UPLOAD_SECRET_ACCESS_KEY=${MINIO}
LANGFUSE_S3_MEDIA_UPLOAD_SECRET_ACCESS_KEY=${MINIO}
LANGFUSE_S3_BATCH_EXPORT_SECRET_ACCESS_KEY=${MINIO}
EOF

    echo "Langfuse .env created"
else
    echo "Existing .env found. Keeping configuration."
fi

docker compose up -d