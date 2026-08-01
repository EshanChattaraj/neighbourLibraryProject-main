from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.schemas.member import (
    MemberCreate,
    MemberHistoryRead,
    MemberRead,
    MemberUpdate,
    PaginatedMembersResponse,
)
from app.services.library_service import LibraryService
from app.core.auth import get_current_user

router = APIRouter(prefix="/members", tags=["members"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("", response_model=MemberRead)
def create_member(
    payload: MemberCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> MemberRead:
    service = LibraryService(db)
    try:
        member = service.create_member(payload.full_name, payload.email, payload.phone)
        return member
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("", response_model=PaginatedMembersResponse)
def list_members(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 10,
    query: str | None = None,
    status: Annotated[str, Query()] = "active",
    sort_by: Annotated[str, Query()] = "created_at",
    sort_order: Annotated[str, Query()] = "desc",
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> PaginatedMembersResponse:
    service = LibraryService(db)
    members, total = service.member_repository.get_all(
        page=page,
        page_size=page_size,
        query=query,
        status=status,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    return {
        "members": members,
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/{member_id}", response_model=MemberRead)
def get_member(member_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)) -> MemberRead:
    service = LibraryService(db)
    member = service.member_repository.get_by_id(member_id, only_active=True)
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    return member


@router.put("/{member_id}", response_model=MemberRead)
def update_member(
    member_id: int,
    payload: MemberUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> MemberRead:
    service = LibraryService(db)
    try:
        member = service.update_member(member_id, payload.full_name, payload.email, payload.phone)
        return member
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.delete("/{member_id}", response_model=MemberRead)
def deactivate_member(member_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)) -> MemberRead:
    service = LibraryService(db)
    try:
        member = service.deactivate_member(member_id)
        return member
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/{member_id}/history", response_model=list[MemberHistoryRead])
def member_history(member_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)) -> list[MemberHistoryRead]:
    service = LibraryService(db)
    return service.get_member_history(member_id)
