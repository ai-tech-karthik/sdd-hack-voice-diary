from fastapi import APIRouter

router = APIRouter(prefix="/persona", tags=["persona"])

@router.get("/graph")
def get_graph():
    return {"nodes": [], "links": []}
