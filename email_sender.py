# examples.py - How to use the email service in your other code

from email_service import EmailService, send_report_file, send_report_content

# Method 1: Simple one-liner functions
def example_simple_usage():
    """Simple usage with convenience functions"""
    
    # Send a file directly
    success = send_report_file(
            file_path="logs/report.txt",
        recipient_email="johnx35753@gmail.com",
        subject="Flight ticket search result",
        additional_message="Here are your latest flight search results:"
    )
    
    if success:
        print("✅ Report sent successfully!")
    else:
        print("❌ Failed to send report")

# Method 2: Send content directly (without file)
def example_send_content():
    """Send report content without saving to file first"""
    
    # Your flight search results as a string
    search_results = """
Flight Search Results - 2025-08-03

Route: New York (JFK) → Los Angeles (LAX)
Date: 2025-08-15

Found Flights:
1. American Airlines AA123 - $299 (Departure: 08:00, Arrival: 11:30)
2. Delta Airlines DL456 - $315 (Departure: 14:20, Arrival: 17:50)
3. JetBlue B6789 - $289 (Departure: 19:45, Arrival: 23:15)

Best Deal: JetBlue B6789 - $289
    """
    
    success = send_report_content(
            report_content=search_results,
        recipient_email="johnx35753@gmail.com",
        subject="Flight ticket search result - NYC to LAX",
        additional_message="Great news! We found some excellent flight deals for you:"
    )
    
    return success

# Method 3: Advanced usage with EmailService class
def example_advanced_usage():
    """Advanced usage with EmailService class for multiple operations"""
    
    # Create email service instance (reusable)
    email_service = EmailService(
            sender_email="flightticketmonitor@tianshen.store",
        sender_name="Flight Ticket Monitor"
    )
    
    # Check if service is available
    if not email_service.is_available():
        print("❌ Email service not available")
        return False
    
    # Send to single recipient
    success1 = email_service.send_text_file(
            file_path="logs/report.txt",
        recipient_email="johnx35753@gmail.com",
        subject="Flight ticket search result"
    )
    
    # Send to multiple recipients
    recipients = [
            "johnx35753@gmail.com",
        "user2@example.com",
        "user3@example.com"
    ]
    
    results = email_service.send_to_multiple(
            file_path="logs/report.txt",
        recipient_emails=recipients,
        subject="Flight ticket search result",
        additional_message="Weekly flight deals report:"
    )
    
    # Check results
    for email, success in results.items():
        status = "✅ Success" if success else "❌ Failed"
        print(f"{status}: {email}")
    
    return all(results.values())

# Method 4: Integration with your flight search process
def flight_search_and_notify(search_params, recipient_email):
    """Example of how to integrate with your flight search process"""
    
    # Your flight search logic here
    # search_results = your_flight_search_function(search_params)
    
    # For demonstration, using mock data
    search_results = f"""
Flight Search Results - {search_params.get('date', 'Today')}

Route: {search_params.get('from', 'Unknown')} → {search_params.get('to', 'Unknown')}
Passengers: {search_params.get('passengers', 1)}

Search completed successfully!
Found {search_params.get('found_flights', 5)} flights.
    """
    
    # Send the results
    success = send_report_content(
            report_content=search_results,
        recipient_email=recipient_email,
        subject=f"Flight Search: {search_params.get('from')} → {search_params.get('to')}",
        additional_message="Your flight search has completed!"
    )
    
    return success

# Method 5: Error handling example
def example_with_error_handling():
    """Example with proper error handling"""
    
    try:
        email_service = EmailService()
        
        if not email_service.is_available():
            raise Exception("SMTP server not available")
        
        success = email_service.send_text_file(
                file_path="logs/report.txt",
            recipient_email="johnx35753@gmail.com"
        )
        
        if not success:
            raise Exception("Failed to send email")
            
        print("✅ Email sent successfully!")
        return True
        
    except FileNotFoundError:
        print("❌ Report file not found")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("=== Email Service Usage Examples ===\n")
    
    # Example 1: Simple file sending
    print("1. Simple file sending:")
    example_simple_usage()
    print()
    
    # Example 2: Send content directly
    print("2. Send content directly:")
    example_send_content()
    print()
    
    # Example 3: Advanced usage
    print("3. Advanced usage:")
    example_advanced_usage()
    print()
    
    # Example 4: Integration example
    print("4. Integration with flight search:")
    search_params = {
            'from': 'NYC',
        'to': 'LAX', 
        'date': '2025-08-15',
        'passengers': 2,
        'found_flights': 8
    }
    flight_search_and_notify(search_params, "johnx35753@gmail.com")
    print()
    
    # Example 5: Error handling
    print("5. With error handling:")
    example_with_error_handling()
