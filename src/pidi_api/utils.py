def clean_period_value(period: int | str) -> int:
    return max(0, int(period))


def validate_client(client: str) -> str | None:
    if _check_client(client):
        return client

    return None


def _check_client(client: str) -> bool:
    if len(client) > 4 * 3 + 3:
        return False

    if len(client_parts := client.split(".")) != 4:
        return False

    if any(not part.isdigit() for part in client_parts):
        return False

    return not any(not 0 <= int(part) < 256 for part in client_parts)
