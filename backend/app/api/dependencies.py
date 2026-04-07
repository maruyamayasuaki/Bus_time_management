from sqlalchemy.orm import Session
from fastapi import Depends

from app.core.database import get_db

DBSession = Depends(get_db)
