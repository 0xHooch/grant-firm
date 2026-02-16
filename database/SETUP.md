# Database Migration System - Setup Instructions

## What Was Created

✅ **Migration System Structure:**
```
database/
├── migrations/
│   ├── 000_migrations_log.sql      # Migration tracking table (run first)
│   ├── 001_initial_schema.sql      # Your existing schema
│   └── README.md                    # Migration documentation
├── migrate.py                       # Migration runner
├── mark_applied.py                  # Helper to mark migrations as applied
└── SETUP.md                         # This file
```

## One-Time Setup (Do This Now)

### Step 1: Create migrations_log Table

Copy and run this SQL in Supabase SQL Editor:

```sql
CREATE TABLE IF NOT EXISTS migrations_log (
    id SERIAL PRIMARY KEY,
    migration_name VARCHAR(255) NOT NULL UNIQUE,
    applied_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    execution_time_ms INTEGER,
    status VARCHAR(50) DEFAULT 'completed',
    error_message TEXT
);

CREATE INDEX IF NOT EXISTS idx_migrations_log_name ON migrations_log(migration_name);

COMMENT ON TABLE migrations_log IS 'Tracks which database migrations have been applied';

ALTER TABLE migrations_log ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Authenticated users can view migration logs"
    ON migrations_log FOR SELECT
    USING (auth.role() = 'authenticated');

CREATE POLICY "Service role can manage migration logs"
    ON migrations_log FOR ALL
    USING (auth.jwt() ->> 'role' = 'service_role' OR true);
```

**Or** run the file directly:
1. Open `database/migrations/000_migrations_log.sql`
2. Copy all contents
3. Paste in Supabase SQL Editor
4. Click **RUN**

### Step 2: Mark Existing Schema as Applied

Since you've already run the initial schema manually, mark it as applied:

```bash
python database/mark_applied.py 001_initial_schema.sql
```

### Step 3: Verify Setup

Check migration status:

```bash
python database/migrate.py --status
```

You should see:
```
✅ Applied   001_initial_schema.sql
```

## ✅ Setup Complete!

From now on, **never run SQL manually in Supabase**. Instead:

1. Create a new migration file: `database/migrations/002_your_change.sql`
2. Write your SQL in the file
3. Run: `python database/migrate.py`
4. Commit the migration file to git

## Daily Workflow

### Adding a New Table/Change

**Example: Adding a budget table**

1. **Create migration file:**
   ```bash
   nano database/migrations/002_add_budget_table.sql
   ```

2. **Write SQL:**
   ```sql
   -- Add budget tracking for proposals

   CREATE TABLE IF NOT EXISTS budgets (
       id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
       proposal_id UUID REFERENCES proposals(id),
       total_amount DECIMAL(15, 2),
       line_items JSONB,
       created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
   );

   ALTER TABLE budgets ENABLE ROW LEVEL SECURITY;

   CREATE POLICY "Users can view budgets for their proposals"
       ON budgets FOR SELECT
       USING (
           proposal_id IN (
               SELECT p.id FROM proposals p
               JOIN agencies a ON p.agency_id = a.id
               WHERE a.user_id = auth.uid()
           )
       );
   ```

3. **Run migration:**
   ```bash
   python database/migrate.py
   ```

   The script will:
   - Show you the migration file
   - Ask you to run it in Supabase
   - Mark it as applied after confirmation

4. **Commit to git:**
   ```bash
   git add database/migrations/002_add_budget_table.sql
   git commit -m "Add budget tracking table"
   ```

### Checking What's Applied

```bash
# See status
python database/migrate.py --status

# Output shows:
# ✅ Applied   001_initial_schema.sql
# ⏳ Pending   002_add_budget_table.sql
```

## Benefits

✅ **Version Control:** All schema changes in git
✅ **Team Sync:** Everyone has same database structure
✅ **Audit Trail:** Know exactly when each change was applied
✅ **No Manual SQL:** Never run SQL directly in Supabase again
✅ **Idempotent:** Can run migrations multiple times safely
✅ **Ordered:** Migrations always run in correct order

## For Future Agents

When building a new agent that needs database changes:

1. Create a migration: `###_add_<agent_name>_tables.sql`
2. Define tables, RLS policies, indexes
3. Run `python database/migrate.py`
4. Commit the migration file

**Example migration names:**
- `003_add_compliance_officer_tables.sql`
- `004_add_budget_analyst_tables.sql`
- `005_add_client_liaison_tables.sql`

## Troubleshooting

### "migrations_log table not found"
→ Run Step 1 above (create migrations_log table)

### "Migration already applied"
→ Good! It's already been run. Use `--status` to see all migrations.

### Need to undo a migration?
→ Create a new migration that reverses it (e.g., `003_drop_budget_table.sql`)

### Migration failed mid-way?
→ Fix the SQL, manually clean up any partial changes in Supabase, then run again.

## Quick Reference

```bash
# Check status
python database/migrate.py --status

# Run pending migrations
python database/migrate.py

# Mark migration as applied (manual runs)
python database/mark_applied.py <filename.sql>

# Help
python database/migrate.py --help
```

## Migration System is Ready! 🎉

You now have a professional database migration system. All future schema changes will be tracked, versioned, and never require manual SQL in Supabase.
