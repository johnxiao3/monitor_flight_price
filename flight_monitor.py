#!/usr/bin/env python3
"""
Flight Price Monitor - 4 Month Summary
Fetches flight prices for the next 4 months and generates a summary report
"""

import requests
import json
import os
import yaml
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from dotenv import load_dotenv
import pandas as pd
from tabulate import tabulate

# Load environment variables
load_dotenv()

@dataclass
class FlightResult:
    """Data class to store flight information"""
    price: int
    airline: str
    flight_number: str
    duration_hours: float
    departure_date: str
    return_date: str
    flight_type: str

class FlightPriceMonitor:
    def __init__(self, config_path: str = "config.yaml"):
        """Initialize the flight price monitor"""
        self.config = self.load_config(config_path)
        self.api_key = os.getenv('HASDATA_API_KEY')
        self.setup_logging()
        
        if not self.api_key:
            raise ValueError("HASDATA_API_KEY not found in environment variables")
    
    def load_config(self, config_path: str) -> Dict:
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r') as file:
                config = yaml.safe_load(file)
                return config
        except FileNotFoundError:
            raise FileNotFoundError(f"Config file not found: {config_path}")
        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML in config file: {e}")
    
    def setup_logging(self):
        """Setup logging configuration"""
        # Create logs directory if it doesn't exist
        os.makedirs('logs', exist_ok=True)
        
        # Setup logging
        log_filename = f"logs/flight_monitor_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        logging.basicConfig(
                level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                    logging.FileHandler(log_filename),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"Flight Price Monitor started - Log file: {log_filename}")
    
    def get_month_date_ranges(self) -> List[Tuple[str, str, str]]:
        """Generate date ranges for the next 4 months"""
        date_ranges = []
        current_date = datetime.now()
        trip_length = self.config['flight']['trip_length']
        
        for month_offset in range(4):
            # Calculate departure date (first week of each month)
            target_month = current_date + timedelta(days=30 * month_offset + 7)
            departure_date = target_month.replace(day=7).strftime('%Y-%m-%d')
            
            # Calculate return date
            return_date = (target_month.replace(day=7) + timedelta(days=trip_length)).strftime('%Y-%m-%d')
            
            # Month name for reporting
            month_name = target_month.strftime('%B %Y')
            
            date_ranges.append((month_name, departure_date, return_date))
        
        return date_ranges
    
    def fetch_flight_data(self, departure_date: str, return_date: str) -> Optional[Dict]:
        """Fetch flight data from HasData API"""
        headers = {
                'x-api-key': self.api_key,
            'Content-Type': 'application/json'
        }
        
        origin = self.config['flight']['origin']
        destination = self.config['flight']['destination']
        
        url = f"https://api.hasdata.com/scrape/google/flights?departureId={origin}&arrivalId={destination}&outboundDate={departure_date}&returnDate={return_date}&stops=nonStop"
        
        try:
            self.logger.info(f"Fetching data for {departure_date} to {return_date}")
            response = requests.get(
                    url, 
                headers=headers, 
                timeout=self.config.get('scraping', {}).get('request_timeout', 30)
            )
            
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 401:
                self.logger.error("Authentication failed - check API key")
                return None
            elif response.status_code == 429:
                self.logger.warning("Rate limit exceeded - waiting before retry")
                return None
            else:
                self.logger.error(f"API request failed with status {response.status_code}: {response.text}")
                return None
                
        except requests.exceptions.Timeout:
            self.logger.error("Request timed out")
            return None
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Network error: {e}")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error: {e}")
            return None
    
    def extract_best_flight(self, data: Dict, departure_date: str, return_date: str) -> Optional[FlightResult]:
        """Extract the best (cheapest) flight from API response"""
        if not data:
            return None
        
        # Check best flights first
        flights_to_check = []
        if 'bestFlights' in data and data['bestFlights']:
            flights_to_check.extend(data['bestFlights'])
        if 'otherFlights' in data and data['otherFlights']:
            flights_to_check.extend(data['otherFlights'])
        
        if not flights_to_check:
            return None
        
        # Find the cheapest flight
        best_flight = min(flights_to_check, key=lambda x: x.get('price', float('inf')))
        
        # Extract flight details
        price = best_flight.get('price', 0)
        flight_type = best_flight.get('type', 'Unknown')
        total_duration_min = best_flight.get('totalDuration', 0)
        duration_hours = round(total_duration_min / 60, 1) if total_duration_min else 0
        
        # Extract airline and flight number from first segment
        airline = "Unknown"
        flight_number = "N/A"
        if 'flights' in best_flight and best_flight['flights']:
            first_segment = best_flight['flights'][0]
            airline = first_segment.get('airline', 'Unknown')
            flight_number = first_segment.get('flightNumber', 'N/A')
        
        return FlightResult(
                price=price,
            airline=airline,
            flight_number=flight_number,
            duration_hours=duration_hours,
            departure_date=departure_date,
            return_date=return_date,
            flight_type=flight_type
        )
    
    def generate_summary_table(self, results: List[Tuple[str, Optional[FlightResult]]]) -> str:
        """Generate a formatted summary table"""
        table_data = []
        
        for month, result in results:
            if result:
                table_data.append([
                        month,
                    f"${result.price:,}",
                    result.airline,
                    result.flight_number,
                    f"{result.duration_hours}h",
                    result.departure_date,
                    result.return_date,
                    result.flight_type
                ])
            else:
                table_data.append([
                        month,
                    "No data",
                    "-",
                    "-",
                    "-",
                    "-",
                    "-",
                    "-"
                ])
        
        headers = [
                "Month",
            "Lowest Price",
            "Airline",
            "Flight #",
            "Duration",
            "Departure",
            "Return",
            "Type"
        ]
        
        return tabulate(table_data, headers=headers, tablefmt="grid")
    
    def save_summary_to_file(self, summary_table: str, results: List[Tuple[str, Optional[FlightResult]]]):
        """Save summary table to log file"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        summary_filename = f"logs/flight_summary_{timestamp}.txt"
        
        with open(summary_filename, 'w') as f:
            f.write("="*80 + "\n")
            f.write("FLIGHT PRICE SUMMARY - 4 MONTH OUTLOOK\n")
            f.write("="*80 + "\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Route: {self.config['flight']['origin']} → {self.config['flight']['destination']}\n")
            f.write(f"Trip Length: {self.config['flight']['trip_length']} days\n")
            f.write(f"Adults: {self.config['flight']['adults']}\n")
            f.write("\n")
            f.write(summary_table)
            f.write("\n\n")
            
            # Add detailed information
            f.write("DETAILED INFORMATION:\n")
            f.write("-" * 40 + "\n")
            for month, result in results:
                f.write(f"\n{month}:\n")
                if result:
                    f.write(f"  Price: ${result.price:,}\n")
                    f.write(f"  Airline: {result.airline} {result.flight_number}\n")
                    f.write(f"  Duration: {result.duration_hours} hours\n")
                    f.write(f"  Dates: {result.departure_date} to {result.return_date}\n")
                    f.write(f"  Type: {result.flight_type}\n")
                else:
                    f.write("  No flight data available\n")
        
        self.logger.info(f"Summary saved to: {summary_filename}")
        return summary_filename
    
    def run_4_month_analysis(self):
        """Run the 4-month flight price analysis"""
        self.logger.info("Starting 4-month flight price analysis")
        
        # Get date ranges for next 4 months
        date_ranges = self.get_month_date_ranges()
        results = []
        
        for month_name, departure_date, return_date in date_ranges:
            self.logger.info(f"Processing {month_name} ({departure_date} to {return_date})")
            
            # Fetch flight data
            flight_data = self.fetch_flight_data(departure_date, return_date)
            
            # Extract best flight
            best_flight = self.extract_best_flight(flight_data, departure_date, return_date)
            
            results.append((month_name, best_flight))
            
            # Add delay between requests
            import time
            min_delay = self.config.get('scraping', {}).get('min_delay', 5)
            max_delay = self.config.get('scraping', {}).get('max_delay', 10)
            delay = (min_delay + max_delay) / 2
            self.logger.info(f"Waiting {delay} seconds before next request...")
            time.sleep(delay)
        
        # Generate summary table
        summary_table = self.generate_summary_table(results)
        
        # Display results
        print("\n" + "="*80)
        print("FLIGHT PRICE SUMMARY - 4 MONTH OUTLOOK")
        print("="*80)
        print(f"Route: {self.config['flight']['origin']} → {self.config['flight']['destination']}")
        print(f"Trip Length: {self.config['flight']['trip_length']} days")
        print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("\n" + summary_table)
        
        # Save to file
        summary_file = self.save_summary_to_file(summary_table, results)
        
        # Generate statistics
        valid_results = [result for _, result in results if result]
        if valid_results:
            prices = [result.price for result in valid_results]
            avg_price = sum(prices) / len(prices)
            min_price = min(prices)
            max_price = max(prices)
            
            print(f"\nPRICE STATISTICS:")
            print(f"Average: ${avg_price:,.0f}")
            print(f"Lowest:  ${min_price:,}")
            print(f"Highest: ${max_price:,}")
            
            # Find best month
            best_month_result = min(valid_results, key=lambda x: x.price)
            best_month = next(month for month, result in results if result == best_month_result)
            print(f"Best Month: {best_month} (${best_month_result.price:,})")
        
        self.logger.info("4-month analysis completed successfully")
        return summary_file, results

def main():
    """Main function to run the flight price monitor"""
    try:
        monitor = FlightPriceMonitor("config.yaml")
        summary_file, results = monitor.run_4_month_analysis()
        
        print(f"\n✅ Analysis complete!")
        print(f"📄 Summary saved to: {summary_file}")
        print(f"📊 Analyzed {len([r for _, r in results if r])} months with data")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        logging.error(f"Fatal error: {e}")

if __name__ == "__main__":
    main()
