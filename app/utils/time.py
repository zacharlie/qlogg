import datetime
import time
from json import JSONEncoder


class Timer:
    def __init__(self, name="Timer"):
        self.name = name

    def __enter__(self):
        self.start = time.perf_counter()
        return self

    def __exit__(self, *args):
        self.end = time.perf_counter()
        self.interval = self.end - self.start
        print(f" {self.name} - Elapsed time: {self.interval:.6f} seconds")


class DateTimeEncoder(JSONEncoder):
    """Custom JSON encoder to handle serialization of datetime objects"""

    def default(self, obj):  # type: ignore
        if isinstance(obj, datetime.datetime):
            return cast_time_to_str(obj)
        return super().default(obj)


def now() -> datetime.datetime:
    """Get the current UTC time"""
    return datetime.datetime.now(datetime.timezone.utc)


def ensure_utc(dt: datetime.datetime) -> datetime.datetime:
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=datetime.timezone.utc)
    return dt.astimezone(datetime.timezone.utc)


def format_time_diff(delta: datetime.timedelta) -> str:
    """Format a timedelta into a human-readable D days, HH:MM:SS.MS format."""
    total_seconds = delta.total_seconds()
    days, remainder = divmod(total_seconds, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{int(days)} days, {int(hours):02d}:{int(minutes):02d}:{seconds:.2f}"


def cast_time_to_str(timestamp_value: str | datetime.datetime | None) -> str | None:
    """Safely convert timestamp to ISO format string or None"""
    if isinstance(timestamp_value, datetime.datetime):
        return timestamp_value.isoformat()
    else:
        try:
            return (
                datetime.datetime.fromisoformat(str(timestamp_value)).isoformat()
                if timestamp_value
                else None
            )
        except ValueError:
            return None


def cast_time_to_ts(
    timestamp_value: str | datetime.datetime | None,
) -> datetime.datetime | None:
    """Safely convert timestamp to datetime object or None"""
    if isinstance(timestamp_value, datetime.datetime):
        return timestamp_value
    else:
        try:
            return (
                datetime.datetime.fromisoformat(str(timestamp_value))
                if timestamp_value
                else None
            )
        except ValueError:
            return None
