from sqlalchemy.orm import Session

from backend.app.agent.model_adapter import PROVIDERS
from backend.app.models.agent_settings import AgentSettings
from backend.app.schemas.agent_settings import AgentSettingsUpdate
from backend.app.services.errors import ServiceValidationError

_SETTINGS_ID = 1
_MODES = ("mixed", "sk_only")
_PROVIDER_FIELDS = ("classifier_provider", "handler_provider", "reviewer_provider")


def get_settings(db: Session) -> AgentSettings:
    settings = db.query(AgentSettings).filter(AgentSettings.id == _SETTINGS_ID).one_or_none()
    if not settings:
        settings = AgentSettings(id=_SETTINGS_ID)
        db.add(settings)
        db.commit()
        db.refresh(settings)
    return settings


def update_settings(db: Session, payload: AgentSettingsUpdate) -> AgentSettings:
    settings = get_settings(db)

    if payload.active_mode is not None:
        if payload.active_mode not in _MODES:
            raise ServiceValidationError(f"지원하지 않는 모드입니다: {payload.active_mode}")
        settings.active_mode = payload.active_mode

    for field in _PROVIDER_FIELDS:
        value = getattr(payload, field)
        if value is None:
            continue
        if value not in PROVIDERS:
            raise ServiceValidationError(f"지원하지 않는 provider입니다: {value}")
        setattr(settings, field, value)

    db.commit()
    db.refresh(settings)
    return settings


def resolve_mixed_providers(db: Session) -> dict:
    settings = get_settings(db)
    return {
        "classifier": settings.classifier_provider,
        "handler": settings.handler_provider,
        "reviewer": settings.reviewer_provider,
    }
