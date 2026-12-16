from typing import Annotated

from pydantic import AfterValidator, BaseModel, Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict

from pidi_api.utils import validate_client


class Settings(BaseSettings):
    api_url: str
    api_password: str

    model_config = SettingsConfigDict(env_file=".env")


class DnsStatus(BaseModel):
    blocking: bool
    timer: float | int = Field(ge=0)


class ClientStatus(BaseModel):
    client: str
    timer: float | int = Field(ge=0)

    @computed_field
    @property
    def blocking(self) -> bool:
        return not self.timer > 0


class DisableRequest(BaseModel):
    device: bool = False
    client: Annotated[str, AfterValidator(validate_client)] | None = None
    period: int = Field(ge=0)
