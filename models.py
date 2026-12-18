from dataclasses import dataclass, field
from datetime import datetime


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


@dataclass
class JobItem:
    source: str
    company: str
    job_id: str
    title: str
    city: str = ""
    recruit_type: str = ""
    category: str = ""
    department: str = ""
    education: str = ""
    experience: str = ""
    description: str = ""
    requirement: str = ""
    url: str = ""
    publish_time: str = ""
    fetched_at: str = field(default_factory=now_str)
