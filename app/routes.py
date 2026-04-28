from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Ticket,Comment
from app.schemas import (
    UserCreate,
    UserResponse,
    TicketCreate,
    TicketResponse,
    TicketStatusUpdate,
    TicketUpdate,
    TicketAssign,
    CommentCreate,
    CommentResponse

)

router = APIRouter()


# -----------------------------------
# User APIs
# -----------------------------------

@router.post("/users", response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user.email).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    new_user = User(
        name=user.name,
        email=user.email,
        role=user.role
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@router.get("/users")
def list_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users


@router.get("/users/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return user


# -----------------------------------
# Ticket APIs
# -----------------------------------

@router.post("/tickets", response_model=TicketResponse)
def create_ticket(ticket: TicketCreate, db: Session = Depends(get_db)):
    creator = db.query(User).filter(User.id == ticket.created_by).first()

    if not creator:
        raise HTTPException(
            status_code=404,
            detail="Creator user not found"
        )

    new_ticket = Ticket(
        title=ticket.title,
        description=ticket.description,
        priority=ticket.priority,
        created_by=ticket.created_by
    )

    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)

    return new_ticket


@router.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return ticket


# -----------------------------------
# Update Ticket Status API
# -----------------------------------

@router.patch("/tickets/{ticket_id}/status")
def update_ticket_status(
    ticket_id: int,
    status_data: TicketStatusUpdate,
    db: Session = Depends(get_db)
):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    allowed_transitions = {
        "open": ["in_progress"],
        "in_progress": ["resolved"],
        "resolved": ["closed"],
        "closed": []
    }

    current_status = ticket.status
    new_status = status_data.status

    if new_status not in allowed_transitions[current_status]:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status transition from {current_status} to {new_status}"
        )

    ticket.status = new_status
    db.commit()
    db.refresh(ticket)

    return {
        "message": "Ticket status updated successfully",
        "new_status": ticket.status
    }


# -----------------------------------
# Assign Ticket to Agent API
# -----------------------------------

@router.patch("/tickets/{ticket_id}/assign")
def assign_ticket(
    ticket_id: int,
    assign_data: TicketAssign,
    db: Session = Depends(get_db)
):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    user = db.query(User).filter(User.id == assign_data.assigned_to).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if user.role != "agent":
        raise HTTPException(
            status_code=400,
            detail="Only users with role agent can be assigned"
        )

    ticket.assigned_to = assign_data.assigned_to
    db.commit()
    db.refresh(ticket)

    return {
        "message": "Ticket assigned successfully",
        "assigned_to": ticket.assigned_to
    }
@router.post("/comments")
def add_comment(
    comment: CommentCreate,
    db: Session = Depends(get_db)
):
    ticket = db.query(Ticket).filter(Ticket.id == comment.ticket_id).first()

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    user = db.query(User).filter(User.id == comment.author_id).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="Author not found"
        )

    new_comment = Comment(
        ticket_id=comment.ticket_id,
        author_id=comment.author_id,
        message=comment.message
    )

    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)

    return {
        "message": "Comment added successfully",
        "comment_id": new_comment.id
    }


@router.get("/comments/{ticket_id}")
def list_comments(ticket_id: int, db: Session = Depends(get_db)):
    comments = db.query(Comment).filter(
        Comment.ticket_id == ticket_id
    ).all()

    return comments
@router.put("/tickets/{ticket_id}")
def update_ticket(
    ticket_id: int,
    ticket_data: TicketUpdate,
    db: Session = Depends(get_db)
):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    user = db.query(User).filter(User.id == ticket_data.user_id).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if ticket.status == "closed" and user.role != "admin":
        raise HTTPException(
            status_code=400,
            detail="Closed tickets can only be updated by admin"
        )

    ticket.title = ticket_data.title
    ticket.description = ticket_data.description
    ticket.priority = ticket_data.priority

    db.commit()
    db.refresh(ticket)

    return {
        "message": "Ticket updated successfully"
    }