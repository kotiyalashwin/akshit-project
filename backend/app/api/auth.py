from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import User
from app.db.session import get_db
from app.services.google_auth import (
    build_flow,
    clear_credentials,
    fetch_user_email,
    load_credentials,
    save_credentials,
)

router = APIRouter(prefix="/auth", tags=["auth"])

FRONTEND_REDIRECT = "http://localhost:5173/settings"


@router.get("/google/login")
def google_login() -> RedirectResponse:
    flow = build_flow()
    auth_url, _ = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
    )
    return RedirectResponse(auth_url, status_code=302)


@router.get("/google/callback")
def google_callback(request: Request, db: Session = Depends(get_db)) -> RedirectResponse:
    code = request.query_params.get("code")
    if not code:
        raise HTTPException(status_code=400, detail="missing authorization code")

    flow = build_flow(state=request.query_params.get("state"))
    flow.fetch_token(code=code)
    creds = flow.credentials
    save_credentials(creds)

    email = fetch_user_email(creds)
    user = db.execute(select(User).where(User.google_email == email)).scalar_one_or_none()
    if user is None:
        user = User(google_email=email)
        db.add(user)
        db.commit()

    return RedirectResponse(FRONTEND_REDIRECT, status_code=302)


@router.get("/status")
def auth_status() -> dict:
    creds = load_credentials()
    if creds is None or not creds.valid:
        return {"connected": False, "email": None}
    try:
        email = fetch_user_email(creds)
    except Exception:
        return {"connected": False, "email": None}
    return {"connected": True, "email": email}


@router.post("/logout", status_code=204)
def auth_logout() -> Response:
    clear_credentials()
    return Response(status_code=204)
