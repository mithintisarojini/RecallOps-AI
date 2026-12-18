import os
from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv(encoding="utf-8-sig")

client = Hindsight(
    base_url="https://api.hindsight.ai",
    api_key=os.getenv("HINDSIGHT_API_KEY")
)

bank_id = "recallops-ai"

print("\n--- STEP 1: RETAIN ---")

result = client.retain(
    bank_id=bank_id,
    content=(
        "Synthetic test incident INC-001. "
        "Service: Payment API. "
        "Error: Database connection pool exhausted. "
        "Root cause: Unclosed database connections. "
        "Failed attempt: Restarting the application. "
        "Successful fix: Closing leaked database connections. "
        "Status: Resolved in synthetic test scenario."
    )
)

print(result)
print("Retain successful")

print("\n--- STEP 2: RECALL ---")

memories = client.recall(
    bank_id=bank_id,
    query="Payment API database connection pool exhausted. What worked and what failed?"
)

print(memories)
print("Recall successful")

print("\n--- STEP 3: REFLECT ---")

reflection = client.reflect(
    bank_id=bank_id,
    query="What should engineers prioritize when the Payment API database connection pool is exhausted?"
)

print(reflection)
print("Reflect successful")

print("\nALL HINDSIGHT TESTS COMPLETED")
