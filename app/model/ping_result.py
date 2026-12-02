from dataclasses import dataclass

@dataclass
class PingResult:
    is_alive: bool
    response_time: float | None