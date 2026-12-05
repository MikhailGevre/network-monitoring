from icmplib import async_ping

from app.config.setting import PingSettings
from app.model.ping_result import PingResult


class PingService:

    def __init__(self, settings: PingSettings):
        self.settings = settings

    async def ping(self, ip_address: str) -> PingResult:
        host = await async_ping(
            address=ip_address,
            count=self.settings.count,
            timeout=self.settings.timeout,
            privileged=self.settings.privileged
        )

        return PingResult(
            is_alive=host.is_alive,
            response_time=host.avg_rtt if host.is_alive else None
        )