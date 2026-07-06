from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from pydantic import BaseModel
from app.schemas.domain import ReviewReport
from app.schemas.user import UserCreate, UserResponse, Token
from app.services.review_service import ReviewService
from app.db.session import get_db
from app.models.user import User
from app.core.security import get_password_hash, verify_password, create_access_token

router = APIRouter()
review_service = ReviewService()

class ReviewRequest(BaseModel):
    code: str
    language: str

@router.get("/status")
async def get_status():
    return {"status": "ok"}

@router.post("/signup", response_model=UserResponse)
async def signup(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).filter(User.email == user_in.email))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = get_password_hash(user_in.password)
    new_user = User(
        email=user_in.email,
        hashed_password=hashed_password,
        full_name=user_in.full_name
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user

@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).filter(User.email == form_data.username))
    user = result.scalars().first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": user.email, "id": user.id})
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/review", response_model=ReviewReport)
async def review_code(request: ReviewRequest):
    try:
        # Route through the enterprise orchestrator
        report = await review_service.execute_review(request.code, request.language)
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/reviews")
async def get_user_reviews(db: AsyncSession = Depends(get_db)):
    # In a real implementation, we'd use a Depends(get_current_user)
    # For MVP, we'll return some mock historical reviews
    return [
        {
            "id": 1,
            "repository": "friendly-hypatia",
            "score": 92,
            "status": "COMPLETED",
            "created_at": "2026-07-06T10:00:00Z"
        },
        {
            "id": 2,
            "repository": "legacy-payment-service",
            "score": 64,
            "status": "COMPLETED",
            "created_at": "2026-07-05T14:30:00Z"
        }
    ]


