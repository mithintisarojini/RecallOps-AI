import json
import uuid
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from database import init_db, get_connection
from schemas import IncidentCreate, FeedbackCreate, MemoryQuery

from incident_agent import (
    analyze_incident,
    compare_memory_modes,
    learn_from_feedback,
    get_learned_insights
)

from hindsight_service import recall_memories, reflect_memories

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("recallops")


@asynccontextmanager
async def lifespan(app):
    init_db()
    yield


app = FastAPI(
    title="RecallOps AI",
    description="Self-Learning Incident Response Agent",
    version="1.0.0",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


def query_db(sql, params=()):
    conn = get_connection()
    try:
        return [
            dict(row)
            for row in conn.execute(sql, params).fetchall()
        ]
    finally:
        conn.close()


def execute_db(sql, params=()):
    conn = get_connection()
    try:
        cursor = conn.execute(sql, params)
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_incident(incident_id):
    rows = query_db(
        "SELECT * FROM incidents WHERE id = ?",
        (incident_id,)
    )

    if not rows:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    return rows[0]


def record_operation(incident_id, operation, status, details=""):
    execute_db(
        """
        INSERT INTO memory_operations
        (incident_id, operation, status, details)
        VALUES (?, ?, ?, ?)
        """,
        (incident_id, operation, status, details)
    )


def service_error(operation, error):
    logger.error(
        "%s failed",
        operation
    )

    return HTTPException(
        status_code=502,
        detail=f"{operation} failed. Check API configuration and credits."
    )


@app.get("/health")
def health():
    query_db("SELECT 1")
    return {
        "status": "healthy",
        "project": "RecallOps AI",
        "database": "connected",
        "external_apis": "not checked by this endpoint"
    }


@app.post("/api/incidents")
def create_incident(data: IncidentCreate):
    incident_id = "INC-" + uuid.uuid4().hex[:8].upper()

    execute_db(
        """
        INSERT INTO incidents
        (id, title, service, environment,
         error_logs, description, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            incident_id,
            data.title,
            data.service,
            data.environment,
            data.error_logs,
            data.description,
            "Open"
        )
    )

    return get_incident(incident_id)


@app.get("/api/incidents")
def list_incidents():
    return query_db(
        "SELECT * FROM incidents ORDER BY created_at DESC"
    )


@app.get("/api/incidents/{incident_id}")
def incident_details(incident_id: str):
    incident = get_incident(incident_id)

    incident["feedback"] = query_db(
        """
        SELECT * FROM feedback
        WHERE incident_id = ?
        ORDER BY created_at DESC
        """,
        (incident_id,)
    )

    return incident


@app.post("/api/incidents/{incident_id}/analyze")
def analyze(incident_id: str, use_memory: bool = True):
    incident = get_incident(incident_id)

    try:
        result = analyze_incident(
            incident,
            use_memory=use_memory
        )

        analysis = result["analysis"]

        execute_db(
            """
            UPDATE incidents
            SET severity = ?,
                analysis = ?,
                retrieved_memories = ?,
                status = CASE
                    WHEN status = 'Resolved' THEN status
                    ELSE 'Analyzed'
                END
            WHERE id = ?
            """,
            (
                analysis.get("severity", "Unknown"),
                json.dumps(analysis),
                json.dumps(result["retrieved_memories"]),
                incident_id
            )
        )

        if use_memory:
            record_operation(
                incident_id,
                "Recall",
                "Success",
                f"Retrieved {result['retrieved_count']} memories"
            )

        return result

    except Exception as error:
        if use_memory:
            record_operation(
                incident_id,
                "Analysis with Recall",
                "Failed"
            )

        raise service_error("Incident analysis", error)


@app.post("/api/incidents/{incident_id}/feedback")
def submit_feedback(
    incident_id: str,
    data: FeedbackCreate
):
    incident = get_incident(incident_id)

    if not data.verified:
        raise HTTPException(
            status_code=400,
            detail="Engineer verification is required."
        )

    feedback_id = execute_db(
        """
        INSERT INTO feedback
        (incident_id, actual_root_cause,
         successful_fix, failed_attempts,
         verified, retained)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            incident_id,
            data.actual_root_cause,
            data.successful_fix,
            data.failed_attempts,
            1,
            0
        )
    )

    execute_db(
        """
        UPDATE incidents
        SET root_cause = ?,
            status = 'Resolved',
            resolved_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (data.actual_root_cause, incident_id)
    )

    try:
        result = learn_from_feedback(
            incident,
            data.model_dump()
        )

        if not result.get("success"):
            raise RuntimeError("Retain unsuccessful")

        execute_db(
            "UPDATE feedback SET retained = 1 WHERE id = ?",
            (feedback_id,)
        )

        record_operation(
            incident_id,
            "Retain",
            "Success",
            "Verified resolution submitted to Hindsight"
        )

        return {
            "success": True,
            "feedback_id": feedback_id,
            "incident_id": incident_id,
            "memory_retained": True,
            "message": "Verified experience retained in Hindsight."
        }

    except Exception as error:
        record_operation(
            incident_id,
            "Retain",
            "Failed"
        )

        logger.error(
            "Retain failed: %s",
            type(error).__name__
        )

        return {
            "success": False,
            "feedback_id": feedback_id,
            "feedback_saved": True,
            "memory_retained": False,
            "message": "Feedback saved locally. Retry memory retention."
        }


@app.post("/api/feedback/{feedback_id}/retry")
def retry_feedback(feedback_id: int):
    rows = query_db(
        "SELECT * FROM feedback WHERE id = ?",
        (feedback_id,)
    )

    if not rows:
        raise HTTPException(404, "Feedback not found")

    feedback = rows[0]

    if feedback["retained"]:
        return {
            "success": True,
            "message": "Already retained"
        }

    incident = get_incident(feedback["incident_id"])

    try:
        result = learn_from_feedback(incident, feedback)

        if not result.get("success"):
            raise RuntimeError("Retain unsuccessful")

        execute_db(
            "UPDATE feedback SET retained = 1 WHERE id = ?",
            (feedback_id,)
        )

        record_operation(
            incident["id"],
            "Retain",
            "Success"
        )

        return {"success": True}

    except Exception as error:
        raise service_error("Memory retention", error)


@app.post("/api/memory/recall")
def memory_recall(data: MemoryQuery):
    try:
        memories = recall_memories(data.query)

        record_operation(
            None,
            "Recall",
            "Success",
            f"Retrieved {len(memories)} memories"
        )

        return {
            "count": len(memories),
            "memories": memories
        }

    except Exception as error:
        raise service_error("Memory recall", error)


@app.post("/api/memory/reflect")
def memory_reflect(data: MemoryQuery):
    try:
        result = reflect_memories(data.query)

        record_operation(
            None,
            "Reflect",
            "Success"
        )

        return {"reflection": result}

    except Exception as error:
        raise service_error("Memory reflection", error)


@app.get("/api/memory/insights")
def memory_insights():
    try:
        return {
            "insights": get_learned_insights()
        }

    except Exception as error:
        raise service_error("Memory insights", error)


@app.get("/api/memory")
def memory_bank():
    return query_db(
        """
        SELECT
            f.*,
            i.title,
            i.service,
            i.environment
        FROM feedback f
        JOIN incidents i
        ON f.incident_id = i.id
        WHERE f.verified = 1
        ORDER BY f.created_at DESC
        """
    )


@app.get("/api/memory/operations")
def memory_operations():
    return query_db(
        """
        SELECT * FROM memory_operations
        ORDER BY id DESC
        LIMIT 100
        """
    )


@app.post("/api/evaluate/{incident_id}")
def evaluate(incident_id: str):
    incident = get_incident(incident_id)

    if incident["status"] == "Resolved" or query_db(
        "SELECT 1 FROM feedback WHERE incident_id = ? LIMIT 1",
        (incident_id,)
    ):
        raise HTTPException(
            409, "Evaluate before submitting feedback."
        )

    try:
        result = compare_memory_modes(incident)

        execute_db(
            """
            UPDATE incidents
            SET baseline_analysis = ?,
                memory_analysis = ?
            WHERE id = ?
            """,
            (
                json.dumps(result["without_memory"]),
                json.dumps(result["with_memory"]),
                incident_id
            )
        )

        record_operation(
            incident_id,
            "Recall",
            "Success",
            "Memory Impact Lab comparison"
        )

        return result

    except Exception as error:
        raise service_error("Memory comparison", error)


@app.get("/api/dashboard")
def dashboard():
    total = query_db(
        "SELECT COUNT(*) AS count FROM incidents"
    )[0]["count"]

    resolved = query_db(
        """
        SELECT COUNT(*) AS count
        FROM incidents WHERE status = 'Resolved'
        """
    )[0]["count"]

    retained = query_db(
        """
        SELECT COUNT(DISTINCT incident_id) AS count
        FROM feedback WHERE retained = 1
        """
    )[0]["count"]

    categories = query_db(
        """
        SELECT service, COUNT(*) AS count
        FROM incidents
        GROUP BY service
        ORDER BY count DESC
        """
    )

    recent = query_db(
        """
        SELECT id, title, service, severity,
               status, created_at
        FROM incidents
        ORDER BY created_at DESC
        LIMIT 5
        """
    )

    return {
        "total_incidents": total,
        "resolved_incidents": resolved,
        "active_incidents": total - resolved,
        "verified_memories": retained,
        "resolution_rate": round(
            resolved / total * 100, 2
        ) if total else 0,
        "service_distribution": categories,
        "recent_incidents": recent
    }


frontend_dist = (
    Path(__file__).resolve().parent.parent
    / "frontend" / "dist"
)

if frontend_dist.exists():
    app.mount(
        "/",
        StaticFiles(
            directory=frontend_dist,
            html=True
        ),
        name="frontend"
    )
else:
    @app.get("/")
    def home():
        return {
            "project": "RecallOps AI",
            "message": "Backend running successfully",
            "api_docs": "/docs"
        }
