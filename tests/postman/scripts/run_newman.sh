#!/usr/bin/env bash
set -euo pipefail

# Runner script for EShop-HW06 Postman Collection via Newman.
# Supply credentials and studentId via environment variables at runtime (never commit secrets).

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
POSTMAN_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

COLLECTION="${POSTMAN_DIR}/collections/EShop-HW06.postman_collection.json"
ENVIRONMENT="${POSTMAN_DIR}/environments/EShop-HW06.postman_environment.json"
REPORT_DIR="${POSTMAN_DIR}/reports"

BASE_URL="${BASE_URL:-http://localhost:3000}"
STUDENT_ID="${STUDENT_ID:-}"
ADMIN_EMAIL="${ADMIN_EMAIL:-}"
ADMIN_PASSWORD="${ADMIN_PASSWORD:-}"
USER_EMAIL="${USER_EMAIL:-}"
USER_PASSWORD="${USER_PASSWORD:-}"

if [[ -z "${STUDENT_ID}" || -z "${ADMIN_EMAIL}" || -z "${ADMIN_PASSWORD}" || -z "${USER_EMAIL}" || -z "${USER_PASSWORD}" ]]; then
  echo "Usage:"
  echo "  STUDENT_ID=<your_student_id> ADMIN_EMAIL=<admin_email> ADMIN_PASSWORD=<admin_pass> USER_EMAIL=<user_email> USER_PASSWORD=<user_pass> bash $0"
  exit 1
fi

mkdir -p "${REPORT_DIR}"

echo "[1/2] Running full EShop-HW06 collection via Newman..."
newman run "${COLLECTION}" \
  -e "${ENVIRONMENT}" \
  --env-var "baseUrl=${BASE_URL}" \
  --env-var "studentId=${STUDENT_ID}" \
  --env-var "adminEmail=${ADMIN_EMAIL}" \
  --env-var "adminPassword=${ADMIN_PASSWORD}" \
  --env-var "userEmail=${USER_EMAIL}" \
  --env-var "userPassword=${USER_PASSWORD}" \
  --reporters cli,json \
  --reporter-json-export "${REPORT_DIR}/newman_full_report.json"

echo "[2/2] Running Data-Driven iterations..."
newman run "${COLLECTION}" \
  --folder "03_Data_Driven_Templates" \
  -e "${ENVIRONMENT}" \
  -d "${POSTMAN_DIR}/data/fr06_test_data.csv" \
  --env-var "baseUrl=${BASE_URL}" \
  --env-var "studentId=${STUDENT_ID}" \
  --env-var "adminEmail=${ADMIN_EMAIL}" \
  --env-var "adminPassword=${ADMIN_PASSWORD}" \
  --env-var "userEmail=${USER_EMAIL}" \
  --env-var "userPassword=${USER_PASSWORD}" \
  --reporters cli
