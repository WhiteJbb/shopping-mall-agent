from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.agent import inquiry_pipeline
from backend.app.agent.model_adapter import PROVIDER_LABELS, PROVIDERS
from backend.app.database import get_db
from backend.app.routers.common import raise_http_error
from backend.app.schemas.admin import AdminLoginRequest, AdminLoginResponse
from backend.app.schemas.agent_settings import (
    AgentSettingsRead,
    AgentSettingsUpdate,
    InquiryCompareRequest,
    InquiryCompareResponse,
)
from backend.app.schemas.customer_inquiry import CustomerInquiryDetailRead, CustomerInquiryRead
from backend.app.services import admin_auth, agent_settings_service, customer_inquiry_service
from backend.app.services.errors import ServiceError


router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.post("/login", response_model=AdminLoginResponse)
def login(payload: AdminLoginRequest):
    token = admin_auth.verify_admin_login(payload.username, payload.password)
    if not token:
        raise HTTPException(status_code=401, detail="아이디 또는 비밀번호가 올바르지 않습니다.")
    return AdminLoginResponse(token=token)


@router.get(
    "/inquiries",
    response_model=list[CustomerInquiryRead],
    dependencies=[Depends(admin_auth.require_admin)],
)
def list_inquiries(db: Session = Depends(get_db)):
    return customer_inquiry_service.list_inquiries(db)


@router.get(
    "/inquiries/{inquiry_id}",
    response_model=CustomerInquiryDetailRead,
    dependencies=[Depends(admin_auth.require_admin)],
)
def get_inquiry(inquiry_id: int, db: Session = Depends(get_db)):
    try:
        return customer_inquiry_service.get_inquiry(db, inquiry_id)
    except ServiceError as error:
        raise_http_error(error)


@router.get(
    "/providers",
    dependencies=[Depends(admin_auth.require_admin)],
)
def list_providers():
    return [{"value": provider, "label": PROVIDER_LABELS[provider]} for provider in PROVIDERS]


@router.get(
    "/settings",
    response_model=AgentSettingsRead,
    dependencies=[Depends(admin_auth.require_admin)],
)
def get_settings(db: Session = Depends(get_db)):
    return agent_settings_service.get_settings(db)


@router.put(
    "/settings",
    response_model=AgentSettingsRead,
    dependencies=[Depends(admin_auth.require_admin)],
)
def update_settings(payload: AgentSettingsUpdate, db: Session = Depends(get_db)):
    try:
        return agent_settings_service.update_settings(db, payload)
    except ServiceError as error:
        raise_http_error(error)


@router.post(
    "/inquiries/compare",
    response_model=InquiryCompareResponse,
    dependencies=[Depends(admin_auth.require_admin)],
)
def compare_inquiry(payload: InquiryCompareRequest, db: Session = Depends(get_db)):
    return inquiry_pipeline.run_inquiry_compare(db, payload.content)


@router.post(
    "/inquiries/{inquiry_id}/actions/approve",
    response_model=CustomerInquiryDetailRead,
    dependencies=[Depends(admin_auth.require_admin)],
)
def approve_inquiry_action(inquiry_id: int, db: Session = Depends(get_db)):
    try:
        return customer_inquiry_service.approve_action(db, inquiry_id)
    except ServiceError as error:
        raise_http_error(error)


@router.post(
    "/inquiries/{inquiry_id}/actions/reject",
    response_model=CustomerInquiryDetailRead,
    dependencies=[Depends(admin_auth.require_admin)],
)
def reject_inquiry_action(inquiry_id: int, db: Session = Depends(get_db)):
    try:
        return customer_inquiry_service.reject_action(db, inquiry_id)
    except ServiceError as error:
        raise_http_error(error)
