-- Query 1: Regional performance against sales targets
-- Returns: region, actual revenue, target amount, % of target
SELECT 
    t.region,
    COALESCE(SUM(o.total_price), 0) AS actual_revenue,
    t.target_amount,
    CASE 
        WHEN t.target_amount > 0 THEN ROUND((COALESCE(SUM(o.total_price), 0) / t.target_amount) * 100, 2)
        ELSE 0 
    END AS pct_of_target
FROM Sales_Targets t
LEFT JOIN Suppliers s ON t.region = s.region
LEFT JOIN Orders o ON s.supplier_id = o.supplier_id 
    -- Filtering for Q4 2025 orders to match the target quarter
    AND o.order_date >= '2025-10-01' 
    AND o.order_date <= '2025-12-31'
WHERE t.quarter = 'Q4-2025'
GROUP BY t.region, t.target_amount;

-- Query 2: Rank top 3 suppliers per region by revenue
SELECT 
    region, 
    farm_name, 
    total_revenue,
    regional_rank
FROM (
    SELECT 
        s.region, 
        s.farm_name, 
        SUM(o.total_price) AS total_revenue,
        RANK() OVER (
            PARTITION BY s.region 
            ORDER BY SUM(o.total_price) DESC
        ) AS regional_rank
    FROM Suppliers s
    JOIN Orders o ON s.supplier_id = o.supplier_id
    GROUP BY s.supplier_id, s.region, s.farm_name
) ranked_suppliers
WHERE regional_rank <= 3;
