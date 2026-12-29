#!/usr/bin/env bash
# Fast shell check for PostgreSQL ACCESS EXCLUSIVE locks in SQL migration files

set -euo pipefail

if [ $# -lt 1 ]; then
  echo "Usage: $0 <path-to-sql-file-or-dir>"
  exit 1
fi

TARGET="$1"

echo "=== Checking SQL Migration Lock Risks for: $TARGET ==="

LOCK_PATTERNS=(
  "ALTER TABLE.*ADD COLUMN.*NOT NULL"
  "CREATE INDEX (?!CONCURRENTLY)"
  "ALTER TABLE.*DROP COLUMN"
  "ALTER TABLE.*RENAME COLUMN"
  "DROP TABLE"
  "TRUNCATE"
  "VACUUM FULL"
)

FOUND_RISKS=0

scan_file() {
  local file="$1"
  for pattern in "${LOCK_PATTERNS[@]}"; do
    if grep -Ei "$pattern" "$file" 2>/dev/null; then
      echo "  [WARNING] High-risk DDL pattern matched in $file: '$pattern'"
      FOUND_RISKS=$((FOUND_RISKS + 1))
    fi
  done
}

if [ -f "$TARGET" ]; then
  scan_file "$TARGET"
elif [ -d "$TARGET" ]; then
  while IFS= read -r sql_file; do
    scan_file "$sql_file"
  done < <(find "$TARGET" -type f -name "*.sql")
else
  echo "Error: Target '$TARGET' not found."
  exit 1
fi

if [ "$FOUND_RISKS" -eq 0 ]; then
  echo "[PASS] No common ACCESS EXCLUSIVE lock risks detected."
  exit 0
else
  echo "[FAIL] $FOUND_RISKS lock risk(s) identified. Review before applying to production."
  exit 1
fi
