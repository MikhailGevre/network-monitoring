from fastapi import FastAPI

from app.controller.device_controller import router

app = FastAPI(title="Network Monitoring API",description="API for network device monitoring",version="1.0.0")

app.include_router(router)