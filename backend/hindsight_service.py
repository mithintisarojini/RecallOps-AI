import os
from pathlib import Path
from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv(
    Path(__file__).parent / ".env",
    encoding="utf-8-sig"
)

BANK_ID = os.getenv("HINDSIGHT_BANK_ID", "recallops-ai")


def get_client():
    return Hindsight(
        base_url=os.getenv(
            "HINDSIGHT_BASE_URL",
            "https://api.hindsight.ai"
        ),
        api_key=os.getenv("HINDSIGHT_API_KEY")
    )


def recall_memories(query):
    client = get_client()

    try:
        response = client.recall(
            bank_id=BANK_ID,
            query=query
        )

        return [
            {
                "id": str(getattr(item, "id", "")),
                "text": item.text
            }
            for item in response.results
        ]

    finally:
        client.close()


def retain_incident(incident, feedback):
    if not feedback.get("verified"):
        raise ValueError("Only verified feedback can be retained.")

    content = f"""
    Incident ID: {incident['id']}
    Title: {incident['title']}
    Service: {incident['service']}
    Environment: {incident['environment']}
    Error logs: {incident['error_logs']}

    Verified root cause:
    {feedback['actual_root_cause']}

    Successful resolution:
    {feedback.get('successful_fix', '')}

    Failed troubleshooting attempts:
    {feedback.get('failed_attempts', '')}

    Outcome: Engineer-confirmed feedback.
    """

    client = get_client()

    try:
        response = client.retain(
            bank_id=BANK_ID,
            content=content,
            document_id=str(incident["id"])
        )

        return {
            "success": True,
            "incident_id": incident["id"],
            "response": str(response)
        }

    finally:
        client.close()


def reflect_memories(query):
    client = get_client()

    try:
        response = client.reflect(
            bank_id=BANK_ID,
            query=query
        )

        return response.text

    finally:
        client.close()
