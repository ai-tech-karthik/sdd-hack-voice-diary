from fastapi import APIRouter

router = APIRouter(prefix="/summaries", tags=["summaries"])

@router.get("/{period}")
def get_summary(period: str):
    return {"content": "No summary yet", "partial": True}
