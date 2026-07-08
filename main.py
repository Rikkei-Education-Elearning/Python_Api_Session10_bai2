from sqlite3 import IntegrityError
from sqlalchemy import Integer, String, ForeignKey, Column, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel

Base = declarative_base()
engine = create_engine('mysql+pymysql://root:Qu4nd3ptr4i!@localhost:3306/VipCard')
app = FastAPI()

class Membership (BaseModel):
    id: int
    card_number: str
    customer_id: int

class CustomerModel(Base):
    __tablename__ = "customers"
    id = Column(Integer, primary_key=True)
    name = Column(String(100))

class MembershipModel(Base):
    __tablename__ = "memberships"
    id = Column(Integer, primary_key=True)
    card_number = Column(String(50), unique=True)
    customer_id = Column(Integer, ForeignKey("customers.id")) # Liên kết khóa ngoại

LocalSession = sessionmaker(bind=engine,  autocommit=False, autoflush=False)

def get_db():
    db = LocalSession()
    try:
        yield db
    finally:
        db.close()

@app.post('/memberships')
def new_membership(membership: Membership, db: Session = Depends(get_db)):
    try: 
        new_membership = MembershipModel(card_number=membership.card_number, customer_id=membership.customer_id)
        if db.query(CustomerModel).filter(CustomerModel.id == membership.customer_id).first() is None:
            raise HTTPException(status_code=400, detail="Customer does not exist")
        db.add(new_membership)
        db.commit()
        db.refresh(new_membership)
        return {"message": "Membership created successfully", "membership_id": new_membership.id}


    except IntegrityError as e:
        db.rollback()
        raise e