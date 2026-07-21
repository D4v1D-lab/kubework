from dataclasses import dataclass
from typing import Literal


Status = Literal["pass", "fail", "warn", "error"]


@dataclass
class ValidationResult:
    check_name: str
    status: Status
    message: str = ""
    details: dict | None = None
