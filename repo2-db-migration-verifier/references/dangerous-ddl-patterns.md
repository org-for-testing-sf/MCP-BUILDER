# Dangerous DDL Patterns Reference

This guide details common database schema modifications in relational systems (PostgreSQL, MySQL, Oracle) that trigger table rewrites, exclusive locks, or production downtime.

---

## 1. Non-Concurrent Index Creation

### The Hazard
In PostgreSQL, a standard `CREATE INDEX` takes a `SHARE` lock on the table. While reads can continue, all `INSERT`, `UPDATE`, and `DELETE` transactions are blocked until index creation completes. On large tables, this can cause transaction queueing and connection exhaustion.

### Safe Alternative
```sql
-- PostgreSQL
CREATE INDEX CONCURRENTLY idx_orders_user_id ON orders(user_id);

-- MySQL 8.0 (Online DDL is default, but specify explicitly)
CREATE INDEX idx_orders_user_id ON orders(user_id) ALGORITHM=INPLACE, LOCK=NONE;
```

---

## 2. Adding NOT NULL Columns Without Defaults

### The Hazard
Adding a `NOT NULL` column to an existing table requires scanning every row to ensure no null values exist. Prior to PostgreSQL 11, adding a column with a default also required rewriting the entire table.

### Safe Alternative (Multi-Step)
```sql
-- Step 1: Add column as NULLABLE (instant metadata change)
ALTER TABLE users ADD COLUMN loyalty_tier VARCHAR(32) DEFAULT 'standard';

-- Step 2: (If backfilling computed values) Backfill historical data in batches
UPDATE users SET loyalty_tier = 'standard' WHERE loyalty_tier IS NULL LIMIT 5000;

-- Step 3: Add NOT NULL constraint with validation
ALTER TABLE users ALTER COLUMN loyalty_tier SET NOT NULL;
```

---

## 3. Direct Column Renames or Drops

### The Hazard
Renaming or dropping a column breaks running instances of the application that are executing queries against the old schema during rolling deployments.

### Safe Alternative: The Expand-Contract Lifecycle
1. **Expand (v1.0)**: Add the new column (`user_email`). Application writes to both `email` and `user_email`, but reads from `email`.
2. **Backfill (v1.1)**: Migrate historical data from `email` to `user_email`.
3. **Switch (v1.2)**: Application reads and writes exclusively to `user_email`.
4. **Contract (v1.3)**: Drop the old `email` column once no active code references it.

---

## 4. Foreign Key Constraints Without Deferred Validation

### The Hazard
Adding a Foreign Key constraint takes a `SHARE ROW EXCLUSIVE` lock on both the child and parent tables while scanning all existing rows to validate referential integrity.

### Safe Alternative
```sql
-- Step 1: Add constraint as NOT VALID (takes brief lock, does not scan existing data)
ALTER TABLE orders
  ADD CONSTRAINT fk_orders_user_id
  FOREIGN KEY (user_id) REFERENCES users(id)
  NOT VALID;

-- Step 2: Validate constraint concurrently (scans data without blocking writes)
ALTER TABLE orders VALIDATE CONSTRAINT fk_orders_user_id;
```
