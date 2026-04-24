import psycopg2
import os
import csv

def get_connection():
    """Establish and return a connection to the PostgreSQL database."""
    return psycopg2.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        database=os.getenv('DB_NAME', 'karoo_db'),
        user=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASS', 'password')
    )

def run_queries_and_export(conn):
    cursor = conn.cursor()
    
    # Query 1: Regional performance against sales targets
    query1 = """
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
        AND o.order_date >= '2025-10-01' 
        AND o.order_date <= '2025-12-31'
    WHERE t.quarter = 'Q4-2025'
    GROUP BY t.region, t.target_amount;
    """
    
    # Query 2: Rank top 3 suppliers per region by revenue
    query2 = """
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
    """
    
    # Execute Query 1 and save to CSV
    cursor.execute(query1)
    performance_results = cursor.fetchall()
    
    with open('q4_performance.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Region', 'Actual Revenue', 'Target Amount', '% of Target'])
        writer.writerows(performance_results)
        
    print("--- Q4 Regional Performance Summary ---")
    for row in performance_results:
        # Convert Decimals/Numbers to float for formatting
        actual = float(row[1]) if row[1] is not None else 0.0
        target = float(row[2]) if row[2] is not None else 0.0
        pct = float(row[3]) if row[3] is not None else 0.0
        print(f"Region: {row[0]} | Revenue: ${actual:.2f} | Target: ${target:.2f} | {pct}%")
        
    # Execute Query 2 and print to console
    cursor.execute(query2)
    ranking_results = cursor.fetchall()
    
    print("\n--- Top 3 Suppliers per Region ---")
    current_region = ""
    for row in ranking_results:
        if row[0] != current_region:
            current_region = row[0]
            print(f"\n[{current_region}]")
        total = float(row[2]) if row[2] is not None else 0.0
        print(f"  {row[3]}. {row[1]} - ${total:.2f}")
        
    cursor.close()

if __name__ == '__main__':
    conn = None
    try:
        conn = get_connection()
        print("Connected to database successfully.\n")
        run_queries_and_export(conn)
        print("\nResults successfully saved to q4_performance.csv")
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        if conn is not None:
            conn.close()
            print("\nDatabase connection closed.")
