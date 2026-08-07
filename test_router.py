from app.models import TicketInput
from app.router_engine import classify_and_route_ticket

if __name__ == "__main__":
    sample_ticket = TicketInput(
        customer_id="CUST-9821",
        subject="Production DB throws 500 error on checkout",
        description="Every time a customer clicks 'Pay Now', our checkout service crashes with a 500 Internal Server Error. Sales are blocked!"
    )

    print("Sending ticket to Groq LLM Classifier...")
    result, duration = classify_and_route_ticket(sample_ticket)

    print("\n" + "="*50)
    print(f"Processing Time: {duration} ms")
    print(f"Category:        {result.category.value}")
    print(f"Urgency:         {result.urgency.value}")
    print(f"Confidence:      {result.confidence_score}")
    print(f"Reasoning:       {result.reasoning}")
    print(f"Keywords:        {result.detected_keywords}")
    print(f"\nAuto-Reply Draft:\n{result.auto_reply_draft}")
    print("="*50)
