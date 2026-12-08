from pydantic import BaseModel, computed_field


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
