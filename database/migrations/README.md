# Database Migrations

This directory contains all database schema migrations for the Grant Services AI Firm.

## Migration System Overview

The migration system ensures:
- ✅ Database schema changes are versioned and tracked
- ✅ Migrations are applied in order automatically
- ✅ No manual SQL execution needed in Supabase
- ✅ Team members always have the same database schema
- ✅ Rollback capability (if needed)

## First-Time Setup

### Step 1: Create migrations_log Table

Run this SQL **once** in Supabase SQL Editor:

```bash
# Copy the contents of 000_migrations_log.sql and run in Supabase
```

Or manually create the table:
```sql
CREATE TABLE IF NOT EXISTS migrations_log (
    id SERIAL PRIMARY KEY,
    migration_name VARCHAR(255) NOT NULL UNIQUE,
    applied_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    execution_time_ms INTEGER,
    status VARCHAR(50) DEFAULT 'completed',
    error_message TEXT
);
```

### Step 2: Apply Initial Schema

Since you've already manually run the initial schema, we need to mark it as applied:

```bash
python database/migrate.py
```

The migration runner will:
1. Detect that 001_initial_schema.sql hasn't been applied
2. Prompt you to run it in Supabase (you can skip since it's already applied)
3. Mark it as applied in migrations_log

## Daily Usage

### Running Migrations

```bash
# Run all pending migrations
python database/migrate.py

# Check migration status
python database/migrate.py --status

# Show help
python database/migrate.py --help
```

### Creating a New Migration

When you need to change the database schema:

1. **Create a new migration file** with the next number:
   ```bash
   touch database/migrations/002_add_budget_table.sql
   ```

2. **Write your SQL** in the file:
   ```sql
   -- Add budget tracking table

   CREATE TABLE IF NOT EXISTS budgets (
       id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
       proposal_id UUID REFERENCES proposals(id),
       total_amount DECIMAL(15, 2),
       created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
   );

   -- Enable RLS
   ALTER TABLE budgets ENABLE ROW LEVEL SECURITY;

   -- Add RLS policies
   CREATE POLICY "Users can view budgets for their proposals"
       ON budgets FOR SELECT
       USING (
           proposal_id IN (
               SELECT id FROM proposals WHERE agency_id IN (
                   SELECT id FROM agencies WHERE user_id = auth.uid()
               )
           )
       );
   ```

3. **Run the migration**:
   ```bash
   python database/migrate.py
   ```

4. **Commit the migration file** to git:
   ```bash
   git add database/migrations/002_add_budget_table.sql
   git commit -m "Add budget tracking table"
   ```

## Migration Naming Convention

Format: `###_description.sql`

- `###` = Three-digit number (001, 002, 003, etc.)
- `description` = Short snake_case description
- `.sql` = File extension

**Examples:**
- ✅ `001_initial_schema.sql`
- ✅ `002_add_budget_table.sql`
- ✅ `003_add_email_templates.sql`
- ❌ `1_schema.sql` (number should be 3 digits)
- ❌ `002-add-budget.sql` (use underscores, not hyphens)

## Migration Best Practices

### DO:
- ✅ Use `CREATE TABLE IF NOT EXISTS` for idempotency
- ✅ Always enable RLS on new tables
- ✅ Add appropriate indexes
- ✅ Include comments explaining the migration
- ✅ Test migrations on a development database first
- ✅ Keep migrations small and focused
- ✅ Add indexes in the same migration as table creation

### DON'T:
- ❌ Modify existing migration files after they've been applied
- ❌ Delete migration files
- ❌ Skip migration numbers
- ❌ Run SQL manually in Supabase (use migrations instead)
- ❌ Create breaking changes without a migration strategy
- ❌ Forget to commit migration files to git

## Migration File Template

```sql
-- Migration: [Brief description]
-- Purpose: [Why this change is needed]
-- Agent: [Which agent requires this change, if applicable]

-- [Your SQL here]

CREATE TABLE IF NOT EXISTS your_table (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    -- columns here
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Enable RLS
ALTER TABLE your_table ENABLE ROW LEVEL SECURITY;

-- RLS Policies
CREATE POLICY "policy_name"
    ON your_table FOR SELECT
    USING (auth.role() = 'authenticated');

-- Indexes
CREATE INDEX IF NOT EXISTS idx_your_table_field ON your_table(field);

-- Comments
COMMENT ON TABLE your_table IS 'Description of what this table stores';
```

## Existing Migrations

### 000_migrations_log.sql
**Status:** Setup migration (run once manually)
**Purpose:** Creates the migrations tracking table
**Contents:** migrations_log table with RLS policies

### 001_initial_schema.sql
**Status:** Applied
**Purpose:** Initial database schema
**Contents:**
- agencies table
- grants table
- proposals table
- approval_queue table
- scan_logs table
- All RLS policies
- Helper views
- Triggers

## Migration Status

Check which migrations have been applied:

```bash
python database/migrate.py --status
```

Output example:
```
Migration Files:
--------------------------------------------------------------------------------
✅ Applied   000_migrations_log.sql
✅ Applied   001_initial_schema.sql
⏳ Pending   002_add_budget_table.sql
```

## Troubleshooting

### "migrations_log table not found"
Run `000_migrations_log.sql` in Supabase SQL Editor first.

### "Migration already applied"
The migration has already been run. Check status with `--status` flag.

### "Migration failed"
1. Check the error message
2. Fix the SQL in the migration file
3. If needed, manually rollback changes in Supabase
4. Run the migration again

### Need to rollback?
Migrations are append-only by default. To rollback:
1. Create a new migration that reverses the changes
2. Name it with the next number (e.g., `003_rollback_budget_table.sql`)
3. Include SQL to drop/alter the tables/columns

## Future Enhancements

When we need more sophisticated migration tooling:
- Automatic rollback support
- Migration testing
- Dry-run mode
- SQL execution via Supabase API
- Migration dependencies
- Data migrations (not just schema)

## Questions?

Read the main database README: `src/database/README.md`
