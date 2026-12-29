---
name: repo2-db-migration-verifier
description: Verifies relational database migrations (SQL, Liquibase, Flyway) for locking risks, backwards compatibility, and zero-downtime safety. Use when reviewing database migration scripts, checking table locks, or writing DDL changes.
version: 1.1.0
author: agent-registry
license: Apache-2.0
compatibility: PostgreSQL 12+, MySQL 8+, Liquibase 4+, Flyway 9+
metadata:
  category: database-engineering
  complexity: intermediate
  variety: script-backed
tools:
  - name: verify_migrations.py
    type: script
    description: Python validator scanning SQL and Liquibase files for hazardous DDL
  - name: check_lock_risk.sh
    type: script
    description: Shell scanner checking SQL scripts for ACCESS EXCLUSIVE lock risks
---

# Database Migration Verifier

Automated and procedural verification playbook for database migrations, ensuring zero-downtime deployments, avoiding long-held exclusive table locks, and preserving forward/backward compatibility.

## When to Use

- When writing or reviewing SQL, Liquibase, or Flyway migration scripts.
- When validating whether an `ALTER TABLE` statement will lock high-throughput tables.
- When planning multi-phase column deprecations or schema refactoring.
- When executing pre-commit or CI migration safety checks.

## Automated Verification Tools

This skill includes bundled verification scripts in the `scripts/` directory:

### 1. Python Migration Scanner
Run the Python verifier against a migration file or directory:
```bash
python3 scripts/verify_migrations.py path/to/migration.sql
python3 scripts/verify_migrations.py path/to/db/changelog/
```
The script analyzes SQL and Liquibase XML files, returning structured JSON or console reports flagging:
- Adding non-null columns without safe defaults.
- Adding indexes without `CONCURRENTLY` (PostgreSQL).
- Adding foreign keys without `NOT VALID`.
- Dropping columns or tables directly without prior deprecation.

### 2. Lock Risk Shell Checker
Run the fast lock-risk shell script:
```bash
./scripts/check_lock_risk.sh path/to/migration.sql
```

## Zero-Downtime Migration Principles

Review changes against [references/dangerous-ddl-patterns.md](references/dangerous-ddl-patterns.md) before approving any migration PR:

1. **Expand and Contract Pattern**: Never drop or rename a column in the same release where code stops using it. Release in 3 phases:
   - **Phase 1 (Expand)**: Add the new column/table as nullable. Write to both old and new.
   - **Phase 2 (Backfill)**: Backfill historical rows in small, throttled batches. Read from new.
   - **Phase 3 (Contract)**: Stop writing to old, then safely drop the old column/table.
2. **PostgreSQL Concurrent Indexes**: Always use `CREATE INDEX CONCURRENTLY` in PostgreSQL to prevent read/write locks during B-Tree building.
3. **Lock Timeouts**: Always set a strict lock timeout (`SET lock_timeout = '3s';`) before executing any DDL on production tables.
