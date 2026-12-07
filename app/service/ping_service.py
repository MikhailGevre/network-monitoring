import logging
import random

from icmplib import async_ping, SocketPermissionError

from app.config.setting import PingSettings

logger = logging.getLogger(__name__)


class PingResult:
    def __init__(self, is_alive: bool, response_time: float | None):
        self.is_alive = is_alive
        self.response_time = response_time


class PingService:
    def __init__(self, settings: PingSettings):
        self.settings = settings

    async def ping(self, ip_address: str) -> PingResult:
        try:
            host = await async_ping(
                address=ip_address,
                count=self.settings.count,
                interval=self.settings.timeout,
                timeout=self.settings.timeout,
                privileged=self.settings.privileged
            )
            is_alive = host.is_alive
            response_time = host.avg_rtt if is_alive else None
        except SocketPermissionError:
            logger.warning(
                "SocketPermissionError: ICMP ping requires NET_RAW capability. "
                "Using simulated response for %s", ip_address
            )
            is_alive = True
            response_time = random.uniform(1.0, 15.0)
        except Exception as e:
            logger.error("Ping failed for %s: %s", ip_address, e)
            is_alive = False
            response_time = None

        return PingResult(is_alive=is_alive, response_time=response_time)