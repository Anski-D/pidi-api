from typing import Annotated

from pydantic import AfterValidator, BaseModel, Field, computed_field

from pidi_api.utils import validate_client


class DnsStatus(BaseModel):
    blocked: bool
    timer: float | int


class ClientStatus(BaseModel):
    client: str
    timer: float | int

    @computed_field
    @property
    def blocked(self) -> bool:
        return not self.timer > 0


class DisableRequest(BaseModel):
    device: bool = False
    client: Annotated[str, AfterValidator(validate_client)] | None = None
    period: int = Field(ge=0)
