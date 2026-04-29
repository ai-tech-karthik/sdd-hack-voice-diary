from fastapi import APIRouter

router = APIRouter(prefix="/admin", tags=["admin"])

@router.post("/set-pin")
def set_pin():
    return {"success": True}

@router.post("/verify-pin")
def verify_pin():
    return {"success": True}
