"""Request and response contracts for non-persistent onboarding previews."""
from __future__ import annotations

from enum import Enum
from typing import List

from pydantic import BaseModel, ConfigDict, Field, constr


class TeamSize(str, Enum):
    SOLO = "solo"
    SMALL = "2-10"
    MID = "11-50"
    LARGE = "51-200"
    ENTERPRISE = "201+"


class DataSource(str, Enum):
    CSV_EXCEL = "csv_excel"
    SHOPIFY = "shopify"
    WOOCOMMERCE = "woocommerce"
    REST_API = "rest_api"
    DATA_WAREHOUSE = "data_warehouse"


class GrowthGoal(str, Enum):
    REPEAT_PURCHASES = "repeat_purchases"
    GROSS_MARGIN = "gross_margin"
    REVENUE_GROWTH = "revenue_growth"
    DISCOUNT_DEPENDENCY = "discount_dependency"
    CUSTOMER_LIFETIME_VALUE = "customer_lifetime_value"


class OnboardingPreviewRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    organization_name: constr(strip_whitespace=True, min_length=2, max_length=80)
    industry: constr(strip_whitespace=True, min_length=2, max_length=80)
    team_size: TeamSize
    currency: constr(pattern=r"^[A-Z]{3}$")
    timezone: constr(strip_whitespace=True, min_length=1, max_length=64)
    data_sources: List[DataSource] = Field(default_factory=list, max_length=5)
    growth_goals: List[GrowthGoal] = Field(min_length=1, max_length=5)


class OnboardingPreviewResponse(BaseModel):
    status: str = "preview"
    persistence: str = "disabled"
    message: str
    setup_brief: OnboardingPreviewRequest
