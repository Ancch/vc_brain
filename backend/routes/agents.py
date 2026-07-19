# =============================================
# VC Brain — Agent Hub Routes
# =============================================
from fastapi import APIRouter, HTTPException, BackgroundTasks
from agents.pipeline import run_application_pipeline
import db

router = APIRouter()

AGENT_ENDPOINTS = {
    "sourcing": {"method": "POST", "path": "/api/sourcing/run"},
    "screening": {"method": "POST", "path": "/api/agents/reprocess"},
    "diligence": {"method": "POST", "path": "/api/agents/reprocess"},
    "memo": {"method": "POST", "path": "/api/agents/reprocess"},
    "memory": {"method": "GET", "path": "/api/applications/"},
}


def _process_latest_application(app_id: str, raw_text: str):
    try:
        run_application_pipeline(raw_text, app_id)
    except Exception as e:
        print(f"[AgentHub] Pipeline failed for {app_id}: {e}")
        db.update_application_status(app_id, "failed")


@router.get("/")
async def list_agents():
    return {
        "agents": [
            {"id": "sourcing", "name": "Sourcing Agent", "status": "online"},
            {"id": "screening", "name": "Screening Agent", "status": "online"},
            {"id": "diligence", "name": "Diligence Agent", "status": "online"},
            {"id": "memo", "name": "Memo Agent", "status": "online"},
            {"id": "memory", "name": "Memory Layer", "status": "online"},
        ]
    }


@router.post("/reprocess")
async def reprocess_latest_application(background_tasks: BackgroundTasks):
    """Re-run the full agent pipeline on the most recent application."""
    apps = db.get_all_applications()
    if not apps:
        raise HTTPException(
            status_code=404,
            detail="No applications found. Upload a pitch deck or import a signal first.",
        )

    latest = apps[0]
    app_id = latest.get("id")
    raw_text = latest.get("raw_text", "")

    if not raw_text:
        raise HTTPException(status_code=400, detail="Latest application has no pitch text to process.")

    db.update_application_status(app_id, "screening")
    background_tasks.add_task(_process_latest_application, app_id, raw_text)

    return {
        "status": "accepted",
        "application_id": app_id,
        "message": "Agent pipeline started on latest application.",
    }


@router.post("/run/{agent_id}")
async def run_agent(agent_id: str, background_tasks: BackgroundTasks):
    """Trigger a specific agent from the Agent Hub UI."""
    if agent_id == "memory":
        apps = db.get_all_applications()
        return {"status": "ok", "applications": len(apps), "message": "Memory layer synced."}

    if agent_id == "sourcing":
        from routes.sourcing import trigger_outbound_scan
        return await trigger_outbound_scan({"source": "all"})

    if agent_id in {"screening", "diligence", "memo"}:
        return await reprocess_latest_application(background_tasks)

    raise HTTPException(status_code=404, detail=f"Unknown agent: {agent_id}")
