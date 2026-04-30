from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import AsyncGenerator, Optional

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import JobApplication
from schemas import (
    ApplicationCreate,
    ApplicationRead,
    ApplicationStatus,
    ApplicationUpdate,
    StatsResponse,
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Personal Job Application Tracker",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/")
def root() -> dict:
    return {
        "message": "Personal Job Application Tracker API",
        "docs": "/docs",
    }


@app.post(
    "/applications/",
    response_model=ApplicationRead,
    status_code=status.HTTP_201_CREATED,
)
def create_application(
    payload: ApplicationCreate,
    db: Session = Depends(get_db),
) -> JobApplication:
    application = JobApplication(**payload.model_dump())
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


# /applications/stats must be declared before /applications/{application_id}
# so FastAPI matches the literal path segment before the dynamic one.
@app.get("/applications/stats", response_model=StatsResponse)
def get_stats(db: Session = Depends(get_db)) -> StatsResponse:
    rows = (
        db.query(JobApplication.status, func.count(JobApplication.id))
        .group_by(JobApplication.status)
        .all()
    )
    counts: dict[str, int] = {row[0]: row[1] for row in rows}
    return StatsResponse(
        applied=counts.get("applied", 0),
        interview=counts.get("interview", 0),
        rejected=counts.get("rejected", 0),
        offer=counts.get("offer", 0),
        accepted=counts.get("accepted", 0),
    )


@app.get("/applications/", response_model=list[ApplicationRead])
def list_applications(
    status: Optional[ApplicationStatus] = Query(default=None),
    db: Session = Depends(get_db),
) -> list[JobApplication]:
    query = db.query(JobApplication)
    if status is not None:
        query = query.filter(JobApplication.status == status.value)
    return query.order_by(JobApplication.applied_date.desc()).all()


@app.get("/applications/{application_id}", response_model=ApplicationRead)
def get_application(
    application_id: int,
    db: Session = Depends(get_db),
) -> JobApplication:
    application = db.get(JobApplication, application_id)
    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")
    return application


@app.put("/applications/{application_id}", response_model=ApplicationRead)
def update_application(
    application_id: int,
    payload: ApplicationUpdate,
    db: Session = Depends(get_db),
) -> JobApplication:
    application = db.get(JobApplication, application_id)
    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(application, field, value)
    application.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(application)
    return application


@app.delete(
    "/applications/{application_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_application(
    application_id: int,
    db: Session = Depends(get_db),
) -> None:
    application = db.get(JobApplication, application_id)
    if application is None:
        raise HTTPException(status_code=404, detail="Application not found")
    db.delete(application)
    db.commit()
