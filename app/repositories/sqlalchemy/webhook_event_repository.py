from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.webhook_event import WebhookEvent
from app.repositories.interfaces.webhook_event_repository import WebhookEventRepository


class SqlAlchemyWebhookEventRepository(WebhookEventRepository):
    def __init__(self, session: Session):
        self.session = session

    def exists(self, *, event_id: str) -> bool:
        query = select(WebhookEvent.id).where(WebhookEvent.event_id == event_id)
        return self.session.scalar(query) is not None

    def create(self, *, webhook_event: WebhookEvent) -> WebhookEvent:
        self.session.add(webhook_event)
        self.session.flush()
        self.session.refresh(webhook_event)
        return webhook_event
