from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FORMAT_102 = re.compile(r"^\d{8}$")


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class InvoiceLine(StrictModel):
    quantity: str
    unit_price_net: str
    net_amount: str
    tax_amount: str
    unit_code: Literal["C62", "HUR", "DAY", "KGM", "MTR"] = "C62"


class ValidateInvoiceRequest(StrictModel):
    invoice_number: str
    issue_date: str
    currency: Literal["EUR"] = "EUR"
    profile: str
    document_type_code: Literal["380", "4461", "5305"] = "380"
    supplier_iban: str
    net_amount: str
    tax_amount: str
    gross_amount: str
    line_items: list[InvoiceLine] = Field(default_factory=list)
    description: str | None = None

    @field_validator("issue_date")
    @classmethod
    def check_date(cls, v: str) -> str:
        if not (ISO_DATE.match(v) or FORMAT_102.match(v)):
            raise ValueError("issue_date: ISO 8601 YYYY-MM-DD oder Format 102 YYYYMMDD")
        return v