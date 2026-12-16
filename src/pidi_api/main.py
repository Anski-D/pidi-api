import logging
import logging.config
from pathlib import Path

import yaml
from fastapi import BackgroundTasks, FastAPI

from pidi_api.models import ClientStatus, DisableRequest, DnsStatus, Settings
from pidi_api.pihole_control import AuthManager, PiholeController

LOGGING_CONFIG = "logging_docker.yaml" if Path(".docker").exists() else "logging.yaml"


def _setup_logging() -> logging.Logger:
    with open(LOGGING_CONFIG) as f:
        config = yaml.safe_load(f)

    logging.config.dictConfig(config)

    return logging.getLogger(
        getattr(__spec__, "parent", None) or Path(__file__).parent.name
    )


log = _setup_logging()

app = FastAPI()

settings = Settings()
auth_manager = AuthManager(settings.api_url, settings.api_password)
pihole_controller = PiholeController(auth_manager)
dns_manager = pihole_controller.get_dns_manager()


@app.get("/dns/status")
def dns_status() -> DnsStatus:
    return dns_manager.check_blocking()


@app.get("/dns/enable")
def dns_enable() -> DnsStatus:
    dns_manager.enable_blocking()

    return dns_manager.check_blocking()


@app.get("/dns/disable/{period}")
def dns_disable(period: int) -> DnsStatus:
    dns_manager.disable_blocking(period)

    return dns_manager.check_blocking()


@app.get("/client/status/{client}")
def client_status(client: str) -> ClientStatus:
    return ClientStatus(
        client=client,
        timer=pihole_controller.query_client_remaining_period(client),
    )


@app.get("/client/enable/{client}")
async def client_enable(client: str) -> ClientStatus:
    await pihole_controller.enable_client(client)

    return ClientStatus(
        client=client,
        timer=pihole_controller.query_client_remaining_period(client),
    )


@app.get("/client/disable/{client}/{period}")
async def client_disable(
    client: str, period: int, background_tasks: BackgroundTasks
) -> ClientStatus:
    background_tasks.add_task(pihole_controller.increase_disable_period, client, period)

    return ClientStatus(
        client=client,
        timer=pihole_controller.query_client_remaining_period(client),
    )


@app.put("/disable")
async def disable(
    request: DisableRequest, background_tasks: BackgroundTasks
) -> DnsStatus | ClientStatus:
    if request.device and request.client is not None:
        background_tasks.add_task(
            pihole_controller.disable_client,
            request.client,
            request.period,
        )

        return ClientStatus(
            client=request.client,
            timer=pihole_controller.query_client_remaining_period(request.client),
        )

    dns_manager.increase_disable_period(request.period)

    return dns_manager.check_blocking()
