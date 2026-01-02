import pandas as pd
from sqlalchemy import create_engine, text

DB_URL = "mysql+pymysql://root:151811@127.0.0.1:3306/appdb"
engine = create_engine(DB_URL)

query_str = """
SELECT 
    e.experiment_id, 
    e.experiment_time, 
    d.manufacturer, 
    d.model,
    e.inspector_id,
    i.name as inspector_name,
    er.pass_flag 
FROM experiment e
JOIN device d ON e.device_id = d.device_id
JOIN inspector i ON e.inspector_id = i.inspector_id
JOIN experiment_result er ON e.experiment_id = er.experiment_id
WHERE 1=1
"""

try:
    with engine.connect() as conn:
        df = pd.read_sql(text(query_str), conn)
    
    print(f"Total rows: {len(df)}")
    if not df.empty:
        print("\n--- Head ---")
        print(df.head())
        print("\n--- Columns ---")
        print(df.columns.tolist())
        print("\n--- Inspector Stats ---")
        print(df.groupby('inspector_name').size())
        print("\n--- Manufacturer Stats ---")
        print(df.groupby('manufacturer')['pass_flag'].mean())
        print("\n--- Daily Trend ---")
        print(df.set_index('experiment_time').resample('D').size().tail(5))
        
        # Check for nulls
        print("\n--- Null Checks ---")
        print(df.isnull().sum())
    else:
        print("DataFrame is empty!")

except Exception as e:
    print(f"Error: {e}")
