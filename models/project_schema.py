from pydantic import BaseModel

class ProjectRequest(BaseModel):
    message: str
    userId: str | None = None
