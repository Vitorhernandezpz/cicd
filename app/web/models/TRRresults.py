from sqlalchemy import Column, String, DateTime, Integer
from database import get_database
from datetime import datetime, timezone
from enum import Enum
db = get_database()



class StatusEnum(Enum):
    APROVADO = "Aprovado"
    REPROVADO = "Reprovado"
    NAO_TESTADO = "Nao Testado"

class TRRResults(db.Model):
   __tablename__ = 'trrresults'
   __table_args__ = {"schema": "public"}

   id = Column(Integer, primary_key=True, autoincrement=True)
   status = Column(String(100), nullable=False)
   # created_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc))
   created_at = Column(DateTime(timezone=True), default=db.func.current_timestamp())
   release = Column(String(8), nullable=False)

   @classmethod
   def to_dict(self, data):
      return {
         "status": data.status,
         "id": data.id,
         "created_at": data.created_at.isoformat(),
         "release": data.release
      }

