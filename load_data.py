import psycopg2
import os
import csv
from psycopg2.extras import execute_values

def get_connection():
    """Establish and return a connection to the PostgreSQL database."""
    return psycopg2.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        database=os.getenv('DB_NAME', 'karoo_db'),
        user=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASS', 'password')
    )

def load_csv_data(conn):
    """Load baseline data from CSV files."""
    cursor = conn.cursor()
    
    # Load Suppliers
    if os.path.exists('suppliers.csv'):
        with open('suppliers.csv', 'r') as f:
            reader = csv.reader(f)
            next(reader) # skip header
            execute_values(
                cursor,
                "INSERT INTO Suppliers (supplier_id, farm_name, region, contact_email) VALUES %s ON CONFLICT DO NOTHING",
                list(reader)
            )
            
    # Load Orders
    if os.path.exists('orders.csv'):
        with open('orders.csv', 'r') as f:
            reader = csv.reader(f)
            next(reader) # skip header
            execute_values(
                cursor,
                "INSERT INTO Orders (order_id, supplier_id, order_date, total_price, status) VALUES %s ON CONFLICT DO NOTHING",
                list(reader)
            )
            
    # Load Sales Targets
    if os.path.exists('targets.csv'):
        with open('targets.csv', 'r') as f:
            reader = csv.reader(f)
            next(reader) # skip header
            execute_values(
                cursor,
                "INSERT INTO Sales_Targets (region, quarter, target_amount) VALUES %s ON CONFLICT DO NOTHING",
                list(reader)
            )
            
    conn.commit()
    cursor.close()
    print("Baseline CSV data loaded.")

def insert_additional_data(conn):
    """Insert the required additional records."""
    cursor = conn.cursor()
    
    # 1. Insert at least 5 harvest records
    harvest_records = [
        (1, 'Apples', '2025-10-15', 500.00, 'A'),
        (2, 'Pears', '2025-10-20', 300.50, 'A'),
        (3, 'Grapes', '2025-11-05', 800.00, 'B'),
        (4, 'Peaches', '2025-11-10', 450.25, 'A'),
        (5, 'Plums', '2025-11-25', 600.00, 'C')
    ]
    execute_values(
        cursor,
        "INSERT INTO Harvest_Log (supplier_id, crop_type, harvest_date, yield_kg, quality_grade) VALUES %s",
        harvest_records
    )
    
    # 2. Insert 4+ additional orders to reach 10+ total for Q4 2025
    additional_orders = [
        (2, '2025-11-20', 1200.00, 'Completed'),
        (3, '2025-12-05', 3400.00, 'Completed'),
        (4, '2025-12-10', 2100.00, 'Pending'),
        (5, '2025-12-15', 1800.00, 'Completed')
    ]
    execute_values(
        cursor,
        "INSERT INTO Orders (supplier_id, order_date, total_price, status) VALUES %s",
        additional_orders
    )
    
    # (Note: 3 sales targets for Western, Eastern, Northern Cape were included in targets.csv)
    
    conn.commit()
    cursor.close()
    print("Additional records (Harvest logs, Orders) inserted.")

if __name__ == '__main__':
    try:
        conn = get_connection()
        print("Connected to database successfully.")
        
        load_csv_data(conn)
        insert_additional_data(conn)
        
        print("Data loading completed.")
    except Exception as e:
        print(f"Error occurred: {e}")
    finally:
        if 'conn' in locals() and conn:
            conn.close()
            print("Database connection closed.")
