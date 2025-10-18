"""Data models for offers, merchants, and click tracking."""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import JSON, Column
from sqlmodel import Field, Relationship, SQLModel


class Merchant(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    contact_email: str
    website_url: Optional[str] = None

    offers: list["Offer"] = Relationship(back_populates="merchant")


class OfferBase(SQLModel):
    title: str
    description: Optional[str] = None
    price: float
    currency: str = "USD"
    availability: str
    url: str
    metadata: dict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False))


class Offer(OfferBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    merchant_id: int = Field(foreign_key="merchant.id")
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    merchant: Optional[Merchant] = Relationship(back_populates="offers")
    clicks: list["ClickEvent"] = Relationship(back_populates="offer")


class OfferCreate(OfferBase):
    merchant_id: int


class OfferRead(OfferBase):
    id: int
    merchant_id: int
    created_at: datetime
    updated_at: datetime


class OfferUpdate(SQLModel):
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    currency: Optional[str] = None
    availability: Optional[str] = None
    url: Optional[str] = None
    metadata: Optional[dict] = None


class ClickEvent(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    offer_id: int = Field(foreign_key="offer.id")
    shopper_query: Optional[str] = None
    cost_per_click: float
    occurred_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    offer: Optional[Offer] = Relationship(back_populates="clicks")


class ClickCreate(SQLModel):
    offer_id: int
    shopper_query: Optional[str] = None
    cost_per_click: float


class BillingLedger(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    merchant_id: int = Field(foreign_key="merchant.id")
    total_spend: float = Field(default=0.0, nullable=False)
    last_updated: datetime = Field(default_factory=datetime.utcnow, nullable=False)
