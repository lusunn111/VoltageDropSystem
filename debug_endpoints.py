import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_endpoint(name, url, params=None):
    print(f"\n--- Testing {name} ---")
    try:
        resp = requests.get(url, params=params)
        print(f"URL: {resp.url}")
        print(f"Status: {resp.status_code}")
        if resp.status_code == 200:
            data = resp.json()
            if isinstance(data, list):
                print(f"Result (List): {len(data)} items")
                if len(data) > 0: print(f"Sample: {data[0]}")
            elif isinstance(data, dict):
                print(f"Result (Dict): {len(data)} keys")
                print(f"Keys: {list(data.keys())}")
                # Print sample of content
                if len(data) > 0:
                    k = list(data.keys())[0]
                    print(f"Sample ({k}): {data[k]}")
            else:
                print(f"Result: {data}")
        else:
            print(f"Error: {resp.text}")
    except Exception as e:
        print(f"Exception: {e}")

# 1. Dashboard Global
test_endpoint("Dashboard Global", f"{BASE_URL}/stats/dashboard")

# 2. Trend
test_endpoint("Trend", f"{BASE_URL}/stats/trend")

# 3. Inspector Workload (with inspector_id=10 from previous debug)
test_endpoint("Inspector Workload (ID=10)", f"{BASE_URL}/stats/workload", params={"inspector_id": 10})

# 4. Inspector Ranking
test_endpoint("Inspector Ranking", f"{BASE_URL}/stats/inspector")

# 5. Failure Analysis
test_endpoint("Failure Analysis", f"{BASE_URL}/stats/failure")

# 6. Manufacturer Rate
test_endpoint("Manufacturer Rate", f"{BASE_URL}/stats/manufacturer")

# 7. Inspector -> Manufacturer Rate (ID=10)
test_endpoint("Inspector -> Manufacturer (ID=10)", f"{BASE_URL}/stats/inspector_manufacturer", params={"inspector_id": 10})

# 8. Inspector -> Product Rate (ID=10)
test_endpoint("Inspector -> Product (ID=10)", f"{BASE_URL}/stats/inspector_product", params={"inspector_id": 10})
