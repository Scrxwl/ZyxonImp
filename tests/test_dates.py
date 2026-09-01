from datetime import datetime, timedelta, timezone

from app.services.dates import format_local_datetime, parse_utc_datetime


def test_parse_sqlite_datetime_marks_value_as_utc() -> None:
    parsed_value = parse_utc_datetime("2026-09-01 15:30:00")

    assert parsed_value == datetime(
        2026,
        9,
        1,
        15,
        30,
        tzinfo=timezone.utc,
    )


def test_format_local_datetime_converts_utc_to_target_timezone() -> None:
    sao_paulo_timezone = timezone(timedelta(hours=-3))

    formatted_value = format_local_datetime(
        "2026-09-01 15:30:00",
        sao_paulo_timezone,
    )

    assert formatted_value == "01/09/2026 12:30"
