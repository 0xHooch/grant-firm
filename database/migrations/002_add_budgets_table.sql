-- Migration: Add budgets table for Budget Analyst agent
-- Purpose: Store line-item budgets with narratives and compliance flags
-- Agent: Budget Analyst

CREATE TABLE IF NOT EXISTS budgets (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    proposal_id UUID REFERENCES proposals(id) ON DELETE CASCADE,
    agency_id UUID REFERENCES agencies(id) ON DELETE CASCADE,
    grant_url TEXT NOT NULL,

    -- Budget line items (stored as JSONB for flexibility)
    personnel JSONB,
    consultants JSONB,
    equipment JSONB,
    supplies JSONB,
    travel JSONB,
    other_costs JSONB,
    indirect_costs JSONB,

    -- Totals
    total_direct_costs DECIMAL(15, 2),
    total_indirect_costs DECIMAL(15, 2),
    total_budget DECIMAL(15, 2),

    -- Narratives and compliance
    budget_narrative TEXT,
    compliance_flags JSONB,  -- Array of {category, issue, reason}
    client_input_needed JSONB,  -- Array of {category, description}

    -- Metadata
    grant_title TEXT,
    match_required BOOLEAN DEFAULT false,
    match_percentage DECIMAL(5, 2),
    indirect_rate_allowed DECIMAL(5, 2),

    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Enable RLS
ALTER TABLE budgets ENABLE ROW LEVEL SECURITY;

-- RLS Policies
CREATE POLICY "Users can view budgets for their agency"
    ON budgets FOR SELECT
    USING (
        agency_id IN (
            SELECT id FROM agencies WHERE user_id = auth.uid()
        )
    );

CREATE POLICY "Users can insert budgets for their agency"
    ON budgets FOR INSERT
    WITH CHECK (
        agency_id IN (
            SELECT id FROM agencies WHERE user_id = auth.uid()
        )
    );

CREATE POLICY "Users can update budgets for their agency"
    ON budgets FOR UPDATE
    USING (
        agency_id IN (
            SELECT id FROM agencies WHERE user_id = auth.uid()
        )
    );

CREATE POLICY "Service role can manage all budgets"
    ON budgets FOR ALL
    USING (auth.jwt() ->> 'role' = 'service_role' OR true);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_budgets_proposal_id ON budgets(proposal_id);
CREATE INDEX IF NOT EXISTS idx_budgets_agency_id ON budgets(agency_id);
CREATE INDEX IF NOT EXISTS idx_budgets_created_at ON budgets(created_at DESC);

-- Comments
COMMENT ON TABLE budgets IS 'Stores line-item budgets with narratives and compliance tracking';
COMMENT ON COLUMN budgets.compliance_flags IS 'Array of compliance issues flagged during budget creation';
COMMENT ON COLUMN budgets.client_input_needed IS 'Array of items requiring actual client data';
