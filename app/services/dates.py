from datetime import datetime, timezone, tzinfo


def parse_utc_datetime(value: str | datetime) -> datetime:
    """Interpreta datas sem fuso do SQLite como datas em UTC."""
    parsed_value = (
        datetime.fromisoformat(value) if isinstance(value, str) else value
    )

    if parsed_value.tzinfo is None:
        return parsed_value.replace(tzinfo=timezone.utc)

    return parsed_value.astimezone(timezone.utc)


def format_local_datetime(
    value: str | datetime,
    target_timezone: tzinfo | None = None,
) -> str:
    """Converte uma data UTC para o fuso local antes de exibi-la."""
    utc_value = parse_utc_datetime(value)
    local_value = utc_value.astimezone(target_timezone)
    return local_value.strftime("%d/%m/%Y %H:%M")
