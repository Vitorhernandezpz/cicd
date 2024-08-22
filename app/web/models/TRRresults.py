from sqlalchemy import Column, String, DateTime, Integer
from database import get_database

db = get_database()

class TRRResults(db.Model):
   __tablename__ = 'trrresults'
   
   id = Column(Integer, primary_key=True, autoincrement=True)
   status = Column(String(100))
   created_at = Column(DateTime, default=db.func.current_timestamp())
   
   @classmethod
   def to_dict(self, data):
      return {
         "status": data.status,
         "id": data.id,
         "created_at": data.created_at,
      }
      
