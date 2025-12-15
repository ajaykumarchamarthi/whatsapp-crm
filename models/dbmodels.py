from sqlalchemy import Column, String, Text, ForeignKey, DateTime, Enum as SQLAEnum
from sqlalchemy.sql import func
from database import Base
from enum import Enum
import uuid

class MessageDirection(str, Enum):
    inbound = "inbound"
    outbound = "outbound"


class MessageStatus(str, Enum):
    sent = "sent"
    delivered = "delivered"
    read = "read"
    failed = "failed"

class Lead(Base):
    __tablename__ = "leads"

    id = Column(String(64), primary_key= True, default= lambda: str(uuid.uuid4()), index= True)
    mobile_number = Column(String(14), unique=True)
    name = Column(String(24))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Message(Base):
    __tablename__ = "messages"

    id = Column(String(64), primary_key= True, default= lambda: str(uuid.uuid4()), index= True)
    lead_id = Column(
        String(64),
        ForeignKey("leads.id"),
        nullable=False,
        index=True
    )
    direction = Column(SQLAEnum(MessageDirection), nullable=False)
    message_type = Column(String(64), nullable=False)
    content = Column(Text)
    whatsapp_message_id = Column(String(128), index= True)
    status = Column(SQLAEnum(MessageStatus), nullable=False, default=MessageStatus.sent)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
