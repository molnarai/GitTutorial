#!/bin/sh
# Build the report and upload it to the environment named in $TARGET.
set -eu
python rides.py data/rides.csv > report.txt
if [ -z "${DEPLOY_URL:-}" ]; then
  echo "DEPLOY_URL is not set for ${TARGET}; the report was built but not uploaded:"
  cat report.txt
  exit 0
fi
curl --fail --silent --show-error \
  --header "Authorization: Bearer ${DEPLOY_TOKEN}" \
  --upload-file report.txt "${DEPLOY_URL}/report.txt"
echo "Uploaded to ${TARGET}"
