from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base_class import Base

class Issue(Base):
    __tablename__ = "issues"

    id = Column(Integer, primary_key=True, index=True)
    review_id = Column(Integer, ForeignKey("reviews.id"), nullable=False)
    
    file_path = Column(String, nullable=False, index=True)
    line_number = Column(Integer, nullable=True)
    column_number = Column(Integer, nullable=True)
    
    severity = Column(String, nullable=False)  # High, Medium, Low, Info
    category = Column(String, nullable=False)  # Security, Performance, Architecture, Lint
    tool = Column(String, nullable=False)      # Ruff, Bandit, SecurityAgent, etc.
    rule_id = Column(String, nullable=True)
    
    message = Column(Text, nullable=False)
    code_snippet = Column(Text, nullable=True)
    suggested_fix = Column(Text, nullable=True)

    review = relationship("Review", back_populates="issues")
