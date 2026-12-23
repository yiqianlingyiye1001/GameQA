#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

docker compose pull       # 只拉新镜像，不编译
docker compose up -d --remove-orphans
docker image prune -f     # 清理旧镜像，省磁盘
echo "部署完成 $(date)"