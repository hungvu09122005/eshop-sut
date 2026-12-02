#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
COLLECTION="${ROOT_DIR}/tests/postman/collections/EShop-HW06.postman_collection.json"
ENVIRONMENT="${ROOT_DIR}/tests/postman/environments/EShop-HW06.postman_environment.json"
OUT_DIR="${ROOT_DIR}/reports/FR06"

BASE_URL="${BASE_URL:-http://localhost:3000}"
STUDENT_ID="${STUDENT_ID:-}"
ADMIN_EMAIL="${ADMIN_EMAIL:-}"
ADMIN_PASSWORD="${ADMIN_PASSWORD:-}"
USER_EMAIL="${USER_EMAIL:-}"
USER_PASSWORD="${USER_PASSWORD:-}"

if [[ -z "${STUDENT_ID}" || -z "${ADMIN_EMAIL}" || -z "${ADMIN_PASSWORD}" || -z "${USER_EMAIL}" || -z "${USER_PASSWORD}" ]]; then
  echo "[ERROR] Missing required runtime variables."
  echo "Usage: STUDENT_ID=<id> ADMIN_EMAIL=<email> ADMIN_PASSWORD=<pass> USER_EMAIL=<email> USER_PASSWORD=<pass> [BASE_URL=http://localhost:3000] bash $0"
  exit 1
fi

CTYPE="$(curl -s -o /dev/null -w '%{content_type}' "${BASE_URL}/api/products" || true)"
if [[ "${CTYPE}" != *"application/json"* ]]; then
  echo "[BLOCKED] ${BASE_URL}/api/products did not return application/json (got: '${CTYPE}'). Ensure EShop Backend API is running at ${BASE_URL}."
  exit 2
fi

mkdir -p "${OUT_DIR}"

newman run "${COLLECTION}" \
  --folder "Common - Health Check" \
  --folder "Common - Authentication" \
  --folder "FR06 - Product Detail View" \
  -e "${ENVIRONMENT}" \
  --env-var "baseUrl=${BASE_URL}" \
  --env-var "studentId=${STUDENT_ID}" \
  --env-var "adminEmail=${ADMIN_EMAIL}" \
  --env-var "adminPassword=${ADMIN_PASSWORD}" \
  --env-var "userEmail=${USER_EMAIL}" \
  --env-var "userPassword=${USER_PASSWORD}" \
  -r cli,htmlextra,json \
  --reporter-htmlextra-export "${OUT_DIR}/FR06_report.html" \
  --reporter-json-export "${OUT_DIR}/FR06_results.json"
