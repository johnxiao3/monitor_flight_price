#!/usr/bin/env python3
"""
Simple HasData API Test - Exact format from official example
"""

import requests
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_hasdata_api():
    """Test HasData API using exact format from their example"""
    
    # Get API key from .env file
    api_key = os.getenv('HASDATA_API_KEY')
    
    if not api_key:
        print("❌ Error: HASDATA_API_KEY not found in .env file")
        print("Please create a .env file with: HASDATA_API_KEY=your_api_key_here")
        return
    
    print(f"✅ API Key loaded: {api_key[:10]}...{api_key[-4:]}")
    
    # Exact headers format from HasData example
    headers = {
            'x-api-key': api_key,
        'Content-Type': 'application/json'
    }
    
    # Test with your route: SEA to PVG (like your original script)
    # Using dates 30 days from now
    from datetime import datetime, timedelta
    departure_date = (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')
    return_date = (datetime.now() + timedelta(days=44)).strftime('%Y-%m-%d')
    
    # Build URL exactly like HasData example
    url = f"https://api.hasdata.com/scrape/google/flights?departureId=SEA&arrivalId=SHA&outboundDate={departure_date}&returnDate={return_date}"
    
    print(f"🔍 Testing with:")
    print(f"   Route: SEA → SHA")
    print(f"   Departure: {departure_date}")
    print(f"   Return: {return_date}")
    print(f"   URL: {url}")
    print("-" * 60)
    
    try:
        # Make the request
        response = requests.get(url, headers=headers, timeout=60)
        
        print(f"📊 Response Status: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ SUCCESS! API call worked!")
            
            data = response.json()
            
            # Check for best flights
            if 'bestFlights' in data and data['bestFlights']:
                print(f"\n🎯 Found {len(data['bestFlights'])} BEST flights:")
                
                for i, flight in enumerate(data['bestFlights'][:3]):
                    price = flight.get('price', 'N/A')
                    flight_type = flight.get('type', 'Unknown')
                    duration = flight.get('totalDuration', 'N/A')
                    
                    print(f"  {i+1}. ${price} ({flight_type}) - {duration} min")
                    
                    # Show first flight segment
                    if 'flights' in flight and flight['flights']:
                        first_flight = flight['flights'][0]
                        airline = first_flight.get('airline', 'Unknown')
                        flight_num = first_flight.get('flightNumber', 'N/A')
                        print(f"     {airline} {flight_num}")
                    print()
            
            # Check for other flights
            if 'otherFlights' in data and data['otherFlights']:
                print(f"🔄 Found {len(data['otherFlights'])} OTHER flights:")
                
                for i, flight in enumerate(data['otherFlights'][:2]):
                    price = flight.get('price', 'N/A')
                    flight_type = flight.get('type', 'Unknown')
                    print(f"  {i+1}. ${price} ({flight_type})")
            
            # Check for price insights
            if 'priceInsights' in data:
                insights = data['priceInsights']
                print(f"\n💰 Price Insights:")
                print(f"   Lowest: ${insights.get('lowestPrice', 'N/A')}")
                print(f"   Level: {insights.get('priceLevel', 'N/A')}")
            
        elif response.status_code == 401:
            print("❌ AUTHENTICATION FAILED")
            print("Your API key might be invalid or expired")
            print(f"Response: {response.text}")
            
        elif response.status_code == 429:
            print("⚠️ RATE LIMIT EXCEEDED")
            print("You've made too many requests. Wait a bit and try again.")
            print(f"Response: {response.text}")
            
        elif response.status_code == 400:
            print("❌ BAD REQUEST")
            print("Check your parameters (dates, airport codes, etc.)")
            print(f"Response: {response.text}")
            
        else:
            print(f"❌ UNEXPECTED ERROR: Status {response.status_code}")
            print(f"Response: {response.text}")
    
    except requests.exceptions.Timeout:
        print("⏰ REQUEST TIMED OUT")
        print("The API is taking too long to respond. Try again later.")
        
    except requests.exceptions.RequestException as e:
        print(f"❌ NETWORK ERROR: {e}")
        
    except json.JSONDecodeError:
        print("❌ INVALID JSON RESPONSE")
        print(f"Raw response: {response.text}")
        
    except Exception as e:
        print(f"❌ UNEXPECTED ERROR: {e}")



if __name__ == "__main__":
    print("🧪 HasData Google Flights API - Simple Test")
    print("=" * 60)
    print("Based on official HasData example format")
    print()
    
    # Test round-trip
    test_hasdata_api()
    
    print("\n" + "=" * 60)
    
    
    print("\n🎉 Test completed!")
    print("If you got results, your API key is working correctly!")
