from icmplib import async_ping

from app.model.ping_result import PingResult


class PingService:

    async def ping(self, ip_address: str) -> PingResult:
        host = await async_ping(address=ip_address, count=1, timeout=2, privileged=False)

        return PingResult(is_alive=host.is_alive, response_time=host.avg_rtt if host.is_alive else None)
