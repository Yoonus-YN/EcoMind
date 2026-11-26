"""Validated request and response models."""
from datetime import date, datetime
from pydantic import BaseModel, Field, field_validator


class ReadingCreate(BaseModel):
    timestamp: datetime
    energy_kwh: float = Field(ge=0, le=1_000_000)


class ApplianceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    category: str = Field(min_length=2, max_length=60)
    power_watts: float = Field(ge=0, le=100_000)
    quantity: int = Field(default=1, ge=1, le=10_000)
    hours_per_day: float = Field(default=1, ge=0, le=24)
    flexible_schedule: bool = False


class BillingRequest(BaseModel):
    consumption_kwh: float = Field(ge=0, le=10_000_000)


class ForecastRequest(BaseModel):
    horizon_days: int = Field(default=7, ge=1, le=30)


class ReviewRequest(BaseModel):
    status: str = Field(pattern="^(reviewed|dismissed|needs_review)$")


class TariffSlabInput(BaseModel):
    lower_kwh: float = Field(ge=0)
    upper_kwh: float | None = Field(default=None, gt=0)
    rate_per_kwh: float = Field(ge=0)
    label: str = Field(min_length=1, max_length=80)

    @field_validator("upper_kwh")
    @classmethod
    def upper_must_exceed_lower(cls, value, info):
        lower = info.data.get("lower_kwh")
        if value is not None and lower is not None and value <= lower:
            raise ValueError("upper_kwh must be greater than lower_kwh")
        return value


class TariffUpdate(BaseModel):
    currency: str = Field(default="LKR", min_length=3, max_length=3)
    slabs: list[TariffSlabInput] = Field(min_length=1, max_length=20)


class SriLankaBillingRequest(BaseModel):
    consumption_kwh: float | None = Field(default=None, ge=0, le=10_000_000)
    customer_category: str = Field(default="domestic", pattern="^(domestic|general_purpose)$")
    tariff_mode: str = Field(default="block", pattern="^(block|tou)$")
    billing_days: int = Field(default=30, ge=1, le=90)
    utility_provider: str = Field(default="CEB", pattern="^(CEB|LECO)$")
    day_kwh: float = Field(default=0, ge=0, le=10_000_000)
    peak_kwh: float = Field(default=0, ge=0, le=10_000_000)
    offpeak_kwh: float = Field(default=0, ge=0, le=10_000_000)


class RegionUpdate(BaseModel):
    utility_provider: str = Field(default="CEB", pattern="^(CEB|LECO)$")
    province: str = Field(default="", max_length=80)
    district: str = Field(default="", max_length=80)
    building_type: str = Field(default="household", max_length=40)
    customer_category: str = Field(default="domestic", pattern="^(domestic|general_purpose)$")
    tariff_mode: str = Field(default="block", pattern="^(block|tou)$")
    language: str = Field(default="en", pattern="^(en|si|ta)$")


class AppliancePresetCreate(BaseModel):
    preset_id: str = Field(min_length=2, max_length=60)
    quantity: int = Field(default=1, ge=1, le=10_000)
    hours_per_day: float = Field(default=1, ge=0, le=24)
    flexible_schedule: bool | None = None
