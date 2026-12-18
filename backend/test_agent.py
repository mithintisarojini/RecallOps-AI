import json
from incident_agent import compare_memory_modes

incident = {
    "id": "TEST-002",
    "title": "Database connection pool exhausted",
    "service": "Payment API",
    "environment": "Production simulation",
    "error_logs": "ERROR: Database connection pool exhausted",
    "description": "Payment requests are failing due to unavailable database connections."
}

print("Starting RecallOps AI analysis...")

result = compare_memory_modes(incident)

print(json.dumps(result, indent=2, ensure_ascii=False))

print("\nRECALLOPS AI TEST COMPLETED")
