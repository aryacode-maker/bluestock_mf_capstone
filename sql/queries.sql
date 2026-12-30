
-- ==========================================
-- BLUESTOCK MUTUAL FUND ANALYTICS
-- 10 ANALYTICAL SQL QUERIES
-- ==========================================

-- QUERY 1: Total AUM by Fund House
SELECT
    fund_house,
    ROUND(SUM(aum_crore), 2) AS total_aum_crore,
    SUM(num_schemes) AS total_schemes
FROM aum_by_fund_house
GROUP BY fund_house
ORDER BY total_aum_crore DESC;


-- QUERY 2: Top 10 Mutual Funds by AUM
SELECT
    amfi_code,
    scheme_name,
    fund_house,
    category,
    ROUND(aum_crore, 2) AS aum_crore
FROM scheme_performance
ORDER BY aum_crore DESC
LIMIT 10;


-- QUERY 3: Latest NAV of Each Mutual Fund
SELECT
    f.amfi_code,
    f.scheme_name,
    n.date,
    n.nav
FROM fund_master f
JOIN nav_history n
    ON f.amfi_code = n.amfi_code
WHERE n.date = (
    SELECT MAX(n2.date)
    FROM nav_history n2
    WHERE n2.amfi_code = n.amfi_code
)
ORDER BY f.scheme_name;


-- QUERY 4: Average Performance by Fund Category
SELECT
    category,
    COUNT(*) AS total_funds,
    ROUND(AVG(return_1yr_pct), 2) AS avg_1yr_return,
    ROUND(AVG(return_3yr_pct), 2) AS avg_3yr_return,
    ROUND(AVG(return_5yr_pct), 2) AS avg_5yr_return,
    ROUND(AVG(sharpe_ratio), 2) AS avg_sharpe_ratio
FROM scheme_performance
GROUP BY category
ORDER BY avg_3yr_return DESC;


-- QUERY 5: Category-wise Net Inflows
SELECT
    category,
    ROUND(SUM(net_inflow_crore), 2) AS total_inflow_crore
FROM category_inflows
GROUP BY category
ORDER BY total_inflow_crore DESC;


-- QUERY 6: Monthly SIP Growth Analysis
SELECT
    month,
    sip_inflow_crore,
    active_sip_accounts_crore,
    new_sip_accounts_lakh,
    yoy_growth_pct
FROM monthly_sip_inflows
ORDER BY month;


-- QUERY 7: Investor Transaction Analysis
SELECT
    transaction_type,
    COUNT(*) AS total_transactions,
    ROUND(SUM(amount_inr), 2) AS total_amount_inr,
    ROUND(AVG(amount_inr), 2) AS average_amount_inr
FROM investor_transactions
GROUP BY transaction_type
ORDER BY total_amount_inr DESC;


-- QUERY 8: State-wise Investor Analysis
SELECT
    state,
    COUNT(DISTINCT investor_id) AS total_investors,
    COUNT(*) AS total_transactions,
    ROUND(SUM(amount_inr), 2) AS total_investment_inr
FROM investor_transactions
GROUP BY state
ORDER BY total_investment_inr DESC;


-- QUERY 9: Sector-wise Portfolio Holdings
SELECT
    sector,
    COUNT(DISTINCT amfi_code) AS number_of_funds,
    ROUND(SUM(weight_pct), 2) AS total_weight_pct,
    ROUND(SUM(market_value_cr), 2) AS total_market_value_cr
FROM portfolio_holdings
GROUP BY sector
ORDER BY total_market_value_cr DESC;


-- QUERY 10: Benchmark Index Performance
SELECT
    index_name,
    MIN(date) AS start_date,
    MAX(date) AS end_date,
    ROUND(
        (
            MAX(CASE WHEN date = (
                SELECT MAX(date)
                FROM benchmark_indices b2
                WHERE b2.index_name = benchmark_indices.index_name
            ) THEN close_value END)
            /
            MIN(CASE WHEN date = (
                SELECT MIN(date)
                FROM benchmark_indices b3
                WHERE b3.index_name = benchmark_indices.index_name
            ) THEN close_value END)
            - 1
        ) * 100,
        2
    ) AS total_return_pct
FROM benchmark_indices
GROUP BY index_name;
