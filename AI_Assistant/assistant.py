
import json
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "analytics_results.json"


def load_data():
    with open(DATA_FILE, encoding="utf-8") as file:
        return json.load(file)


def format_currency(value):
    return f"R$ {value:,.2f}"


def answer_metric(question, data):
    q = question.lower().strip()

    sales = data["sales"]
    orders = data["orders"]
    delivery = data["delivery"]
    reviews = data["reviews"]
    segments = data["customer_segments"]

    # 1. Customer retention recommendations
    if any(word in q for word in ["retention", "retain", "target"]):
        return (
            "CUSTOMER RETENTION RECOMMENDATIONS\n\n"

            f"Need Attention: {segments['Need Attention']:,} customers\n"
            "Action: Run targeted re-engagement campaigns.\n\n"

            f"Hibernating: {segments['Hibernating']:,} customers\n"
            "Action: Use win-back campaigns to encourage repeat purchases.\n\n"

            f"Potential Loyalists: {segments['Potential Loyalists']:,} customers\n"
            "Action: Offer loyalty benefits to encourage repeat purchases.\n\n"

            f"At Risk: {segments['At Risk']:,} customers\n"
            "Action: Test personalized retention offers.\n\n"

            f"Big Spenders: {segments['Big Spenders']:,} customers\n"
            "Action: Provide VIP benefits and personalized offers.\n\n"

            "PRIORITY:\n"
            "Start with Need Attention and Hibernating because they "
            "represent the largest customer groups.\n"
            "Evaluate campaign results using repeat purchase rate "
            "and customer revenue.\n\n"
            "Note: These are proposed strategies based on RFM segments. "
            "Campaign effectiveness has not been measured."
        )

    # 2. Customer segment listing
    if "customer segment" in q or "customer group" in q:
        ranked = sorted(
            segments.items(),
            key=lambda item: item[1],
            reverse=True
        )

        return "Customer segments:\n" + "\n".join(
            f"{name}: {count:,} customers"
            for name, count in ranked
        )

    # 3. Delivery improvement recommendations
    if "delivery" in q and any(
        word in q for word in [
            "improve", "recommend", "action", "performance"
        ]
    ):
        late = delivery["late_orders"]
        valid = delivery["valid_delivered_orders"]
        late_rate = late / valid * 100

        return (
            "DELIVERY PERFORMANCE FINDINGS:\n"
            f"Overall late-delivery rate: {late_rate:.2f}% "
            f"({late:,} orders).\n"
            "Cross-state seller orders: 9.25% late.\n"
            "Same-state seller orders: 6.08% late.\n"
            "Difference: 3.17 percentage points.\n\n"

            "RECOMMENDED BUSINESS ACTIONS:\n"
            "1. Investigate cross-state delivery routes with higher delays.\n"
            "2. Monitor seller dispatch times and carrier performance.\n"
            "3. Review estimated delivery dates for high-delay routes.\n"
            "4. Track late-delivery rates by seller and destination state.\n"
            "5. Compare performance before and after improvements.\n\n"

            "These findings show an association, not proof of causation."
        )

    # 4. Overall business insights
    if any(word in q for word in [
        "insight", "derive", "business analysis"
    ]):
        return (
            "OLIST E-COMMERCE BUSINESS INSIGHTS\n\n"

            "1. SALES PERFORMANCE\n"
            f"Total payment revenue: "
            f"{format_currency(sales['payment_revenue'])}\n"
            f"Average order value: "
            f"{format_currency(sales['average_order_value'])}\n"
            "Business implication: Monitor revenue and average order "
            "value to understand sales performance.\n\n"

            "2. DELIVERY PERFORMANCE\n"
            f"On-time delivery rate: "
            f"{delivery['on_time_rate_percent']:.2f}%\n"
            f"Late deliveries: {delivery['late_orders']:,}\n"
            "Business implication: Investigate delayed deliveries, "
            "especially cross-state routes.\n\n"

            "3. CUSTOMER SEGMENTATION\n"
            f"Need Attention: {segments['Need Attention']:,}\n"
            f"Hibernating: {segments['Hibernating']:,}\n"
            f"Big Spenders: {segments['Big Spenders']:,}\n"
            "Business implication: Consider targeted re-engagement "
            "campaigns for inactive customers and retention strategies "
            "for high-value customers.\n\n"

            "4. CUSTOMER FEEDBACK\n"
            f"Average review score: "
            f"{reviews['average_review_score']:.2f}/5\n"
            f"Total reviews: "
            f"{sum(reviews['score_breakdown'].values()):,}\n"
            "Business implication: Investigate low-rated reviews to "
            "identify areas for service improvement.\n\n"

            "These are observations and suggested actions, not proof "
            "of causation. Recommendations should be tested against "
            "further data."
        )

    # 5. Revenue
    if "revenue" in q or "sales" in q:
        return (
            f"Total payment revenue: "
            f"{format_currency(sales['payment_revenue'])}"
        )

    # 6. Average order value
    if "average order value" in q or "aov" in q:
        return (
            f"Average order value: "
            f"{format_currency(sales['average_order_value'])}"
        )

    # 7. Total orders
    if "total orders" in q or "number of orders" in q:
        return f"Total orders: {orders['total_orders']:,}"

    # 8. Late deliveries
    if "late" in q and "deliver" in q:
        late = delivery["late_orders"]
        valid = delivery["valid_delivered_orders"]
        rate = late / valid * 100

        return (
            f"Late deliveries: {late:,}\n"
            f"Late delivery rate: {rate:.2f}%"
        )

    # 9. On-time deliveries
    if "on time" in q or "on-time" in q:
        return (
            f"On-time deliveries: {delivery['on_time_orders']:,}\n"
            f"On-time delivery rate: "
            f"{delivery['on_time_rate_percent']:.2f}%"
        )

    # 10. Reviews
    if "review" in q or "rating" in q:
        return (
            f"Average review score: "
            f"{reviews['average_review_score']:.2f} out of 5\n"
            f"Total reviews: "
            f"{sum(reviews['score_breakdown'].values()):,}"
        )

    # 11. Order status
    if "order status" in q or "status breakdown" in q:
        return "Order status breakdown:\n" + "\n".join(
            f"{status}: {count:,}"
            for status, count in orders["status_breakdown"].items()
        )

    return None


def ask_ai(question, data):
    prompt = f"""
You are an e-commerce business analytics assistant.

Use simple, professional language.

Rules:
- Do not invent statistics or numerical values.
- Do not claim that an analysis was performed if it was not.
- Do not present assumptions as verified facts.
- If the data does not answer a question, say so.
- Focus on general business explanations, not exact calculations.

PROJECT DATA:
{json.dumps(data, indent=2)}

USER QUESTION:
{question}

Provide a concise business-focused answer.
"""

    payload = {
        "model": "qwen2.5:0.5b",
        "stream": False,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "options": {"temperature": 0.1}
    }

    request = urllib.request.Request(
        "http://localhost:11434/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    with urllib.request.urlopen(request, timeout=180) as response:
        result = json.loads(response.read().decode("utf-8"))

    return result["message"]["content"]


def main():
    data = load_data()

    print("\n" + "=" * 55)
    print("OLIST E-COMMERCE AI ANALYTICS ASSISTANT")
    print("=" * 55)
    print("Python handles exact metrics and verified recommendations.")
    print("Ollama handles general business explanations.")
    print("Type exit to close.")

    while True:
        question = input("\nAsk a business question: ").strip()

        if question.lower() in ("exit", "quit"):
            print("Assistant closed.")
            break

        if not question:
            continue

        result = answer_metric(question, data)

        if result is not None:
            print("\nVERIFIED ANALYTICS:")
            print(result)
        else:
            print("\nAI BUSINESS INSIGHT:")
            try:
                print(ask_ai(question, data))
            except Exception as error:
                print("Ollama connection error:", error)


if __name__ == "__main__":
    main()
