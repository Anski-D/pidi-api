import os

from fastapi import FastAPI, BackgroundTasks
from dotenv import load_dotenv

from pidi_api.pihole_control import AuthManager, PiholeController
from pidi_api.models import DisableRequest, DnsStatus, ClientStatus, Settings

# ENV_FILE = ".env"
# load_dotenv(ENV_FILE)
# API_URL = os.environ["API_URL"]
# API_PASSWORD = os.environ["API_PASSWORD"]

app = FastAPI()

settings = Settings()
# auth_manager = AuthManager(API_URL, API_PASSWORD)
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
def client_enable(client: str) -> ClientStatus:
    pihole_controller.enable_client(client)

    return ClientStatus(
        client=client,
        timer=pihole_controller.query_client_remaining_period(client),
    )


@app.get("/client/disable/{client}/{period}")
async def client_disable(client: str, period: int, background_tasks: BackgroundTasks) -> ClientStatus:
    background_tasks.add_task(pihole_controller.increase_disable_period, client, period)

    return ClientStatus(
        client=client,
        timer=pihole_controller.query_client_remaining_period(client),
    )


@app.put("/disable")
async def disable(request: DisableRequest, background_tasks: BackgroundTasks) -> DnsStatus | ClientStatus:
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