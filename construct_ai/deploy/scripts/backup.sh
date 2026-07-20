#!/bin/bash
set -e

BACKUP_DIR="/backups/constructai/$(date +%Y%m%d_%H%M%S)"
mkdir -p $BACKUP_DIR

echo "Starting PostgreSQL Backup..."
pg_dump -U postgres -h localhost -d constructai -F c -f $BACKUP_DIR/postgres.dump

echo "Starting Neo4j Backup..."
neo4j-admin database backup --to-path=$BACKUP_DIR neo4j

echo "Starting MinIO Backup..."
mc cp -r myminio/documents $BACKUP_DIR/minio/

echo "Backup completed successfully at $BACKUP_DIR"
