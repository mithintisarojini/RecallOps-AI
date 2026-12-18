import time

from hindsight_service import (
    recall_memories,
    retain_incident,
    reflect_memories
)

from groq_service import generate_analysis


def build_memory_query(incident):
    return f"""
    Find relevant historical incidents.

    Title: {incident['title']}
    Service: {incident['service']}
    Environment: {incident['environment']}
    Error: {incident['error_logs']}
    Description: {incident.get('description', '')}

    Retrieve relevant root causes, successful fixes
    and unsuccessful troubleshooting attempts.
    """


def analyze_incident(incident, use_memory=True):
    incident = {
        key: incident.get(key, "")
        for key in [
            "id",
            "title",
            "service",
            "environment",
            "error_logs",
            "description"
        ]
    }
    
    start = time.perf_counter()

    memories = []
    memory_status = "Disabled"

    if use_memory:
        query = build_memory_query(incident)
        memories = recall_memories(query)
        memory_status = "Recall successful"

    analysis = generate_analysis(
        incident=incident,
        memories=memories
    )

    return {
        "incident_id": incident.get("id"),
        "memory_enabled": use_memory,
        "memory_status": memory_status,
        "retrieved_count": len(memories),
        "retrieved_memories": memories,
        "analysis": analysis,
        "response_time_seconds": round(
            time.perf_counter() - start, 2
        )
    }


def compare_memory_modes(incident):
    baseline = analyze_incident(
        incident,
        use_memory=False
    )

    enhanced = analyze_incident(
        incident,
        use_memory=True
    )

    return {
        "without_memory": baseline,
        "with_memory": enhanced,
        "comparison": {
            "memories_retrieved":
                enhanced["retrieved_count"],
            "baseline_response_time":
                baseline["response_time_seconds"],
            "memory_response_time":
                enhanced["response_time_seconds"]
        }
    }


def learn_from_feedback(incident, feedback):
    if not feedback.get("verified"):
        return {
            "success": False,
            "message": "Engineer verification required."
        }

    return retain_incident(incident, feedback)


def get_learned_insights():
    return reflect_memories(
        "Summarize recurring incident patterns, "
        "successful resolutions, failed troubleshooting "
        "attempts and preventive recommendations. "
        "Distinguish synthetic examples from real incidents."
    )
