from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from db.database import engine, Base
from models.user import UserModel
from models.event import EventModel
from models.event_staff import EventStaffModel
from models.event_task import EventTaskModel, TaskCommentModel, TaskAttachmentModel 

from routers import auth, user, event, event_task

Base.metadata.create_all(engine)

app = FastAPI(title="Event Management API")

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": exc.detail
        }
    )

@app.get('/')

                                                                                                                                                                                                  
def health_check():
    return {
        "message": "Server đang hoạt động"
    }

app.include_router(auth.router)
app.include_router(user.router)
app.include_router(event.router)
app.include_router(event_task.router)