from datetime import datetime

from sqlalchemy import (
    String,
    Integer,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Customer(Base):

    __tablename__ = "customers"

    __table_args__ = (
        UniqueConstraint(
            "lead_id",
            name="uq_customers_lead_id"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    full_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(150),
        unique=True,
        nullable=False,
        index=True
    )

    phone: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    address: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    agent_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("agents.id"),
        nullable=False,
        index=True
    )

    lead_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey(
            "leads.id",
            name="fk_customers_lead_id_leads"
        ),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    agent: Mapped["Agent"] = relationship(
        back_populates="customers"
    )

    lead: Mapped["Lead | None"] = relationship(
        back_populates="customer"
    )
