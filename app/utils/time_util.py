from datetime import datetime, timedelta
from typing import Optional, Tuple


class TimeUtil:
    @staticmethod
    def format_datetime(dt: datetime, fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
        if not dt:
            return ""
        return dt.strftime(fmt)

    @staticmethod
    def format_date(dt: datetime, fmt: str = "%Y-%m-%d") -> str:
        if not dt:
            return ""
        return dt.strftime(fmt)

    @staticmethod
    def parse_datetime(dt_str: str, fmt: str = "%Y-%m-%d %H:%M:%S") -> Optional[datetime]:
        try:
            return datetime.strptime(dt_str, fmt)
        except ValueError:
            return None

    @staticmethod
    def is_time_overlap(start1: datetime, end1: datetime, start2: datetime, end2: datetime) -> bool:
        return not (end1 <= start2 or end2 <= start1)