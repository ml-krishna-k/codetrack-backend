#!/usr/bin/env python3
"""
Test the query API functionality.
"""
import requests
import json

def test_query_api():
    """Test the query API with a sample query."""
    print("Testing query API...")
    
    try:
        # Test query
        response = requests.post(
            'http://localhost:8000/api/v1/query',
            json={'query': 'Find users with age greater than 25'}
        )
        
        print(f"Query Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Success: {result.get('success', False)}")
            print(f"Results: {len(result.get('data', []))} items")
            print(f"Execution time: {result.get('execution_time_ms', 0)}ms")
            print(f"Natural language: {result.get('natural_language', 'N/A')}")
            
            if result.get('data'):
                print("\nSample result:")
                print(json.dumps(result['data'][0], indent=2))
            else:
                print("No data returned")
                
        else:
            print(f"Error: {response.text}")
            
    except Exception as e:
        print(f"Error testing query: {e}")

if __name__ == "__main__":
    test_query_api()
