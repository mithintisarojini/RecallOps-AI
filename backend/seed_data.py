import json
import httpx
from pathlib import Path

BASE_URL = "http://127.0.0.1:8000"

dataset_path = (
    Path(__file__).resolve().parent.parent
    / "datasets"
    / "incidents.json"
)

with open(dataset_path, encoding="utf-8-sig") as file:
    incidents = json.load(file)

success = 0
failed = 0
skipped = 0

with httpx.Client(timeout=180) as client:

    existing = client.get(f"{BASE_URL}/api/incidents")
    existing.raise_for_status()
    records = existing.json()

    for item in incidents:

        print(f"\nProcessing: {item['title']}")

        try:
            description = "[RecallOps synthetic v1] " + item["description"]
            if len(description) > 5000:
                raise ValueError("Marked description exceeds 5000 characters.")
            item = {**item, "description": description}
            matches = [
                row for row in records
                if row["title"] == item["title"]
                and row["environment"] == item["environment"]
            ]

            if matches:
                if len(matches) != 1 or any(
                    matches[0].get(k) != item[k]
                    for k in ("service", "error_logs", "description")
                ):
                    raise ValueError("Conflicting incident. Review manually.")
                incident_id = matches[0]["id"]

                details = client.get(
                    f"{BASE_URL}/api/incidents/{incident_id}"
                )
                details.raise_for_status()

                current = details.json()
                if current.get("id") != incident_id or any(
                    current.get(k) != item[k]
                    for k in ("title", "environment", "service", "error_logs", "description")
                ):
                    raise ValueError("Incident changed or missing synthetic marker.")

                feedback_rows = current.get("feedback", [])
                if len(feedback_rows) != 1 or not feedback_rows[0]["verified"] or any(
                    feedback_rows[0].get(k) != item[k]
                    for k in ("actual_root_cause", "successful_fix", "failed_attempts")
                ):
                    raise ValueError("Missing or conflicting seed feedback.")

                if any(f["retained"] for f in feedback_rows):
                    print("Already retained. Skipping.")
                    skipped += 1
                    continue

                pending = [
                    f for f in feedback_rows
                    if f["verified"] and not f["retained"]
                ]

                if pending:
                    retry = client.post(
                        f"{BASE_URL}/api/feedback/{pending[0]['id']}/retry"
                    )
                    retry.raise_for_status()

                    if retry.json().get("success"):
                        success += 1
                        print("Pending memory retained.")
                    else:
                        failed += 1

                    continue

            else:
                incident_data = {
                    key: item[key]
                    for key in [
                        "title",
                        "service",
                        "environment",
                        "error_logs",
                        "description"
                    ]
                }

                response = client.post(
                    f"{BASE_URL}/api/incidents",
                    json=incident_data
                )

                response.raise_for_status()
                created = response.json()
                records.append(created)
                incident_id = created["id"]

            feedback = {
                "actual_root_cause": item["actual_root_cause"],
                "successful_fix": item["successful_fix"],
                "failed_attempts": item["failed_attempts"],
                "verified": True
            }

            response = client.post(
                f"{BASE_URL}/api/incidents/{incident_id}/feedback",
                json=feedback
            )

            response.raise_for_status()
            result = response.json()

            if result.get("memory_retained"):
                success += 1
                print("SUCCESS: Memory retained in Hindsight")
            else:
                failed += 1
                print("FAILED:", result.get("message"))

        except Exception as error:
            failed += 1
            print("ERROR:", str(error))

print("\n" + "=" * 45)
print("RECALLOPS DATASET LOADING COMPLETED")
print("Dataset incidents:", len(incidents))
print("Successfully retained:", success)
print("Already retained:", skipped)
print("Failed:", failed)
print("=" * 45)
