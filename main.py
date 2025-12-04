from fastapi import FastAPI, Depends, HTTPException
from schemas import TodoUpdate, TodoCreate
from sqlalchemy.orm import Session
from database import session_local, Base, engine
from models import Todo

Base.metadata.create_all(bind=engine)

app = FastAPI()

# Dependency


def get_db():
    db = session_local()
    try:
        yield db
    finally:
        db.close()


@app.post("/todos", response_model=TodoUpdate)
def create(todo: TodoCreate, db: Session = Depends(get_db)):

    db_todo = Todo(**todo.dict())

    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo

#  This is for get the todos


@app.get("/todos", response_model=list[TodoUpdate])
def read_todos(db: Session = Depends(get_db)):
    todos = db.query(Todo).all()
    return todos


# This is for get single todo
@app.get("/todos/{id}", response_model=TodoUpdate)
def read_todo(id: int, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == id).first()
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo

# This is for update the todo
@app.put("/todos/{id}",response_model=TodoUpdate)
def update_todo(id: int, updated_todo: TodoCreate, db: Session = Depends(get_db)):
	todo = db.query(Todo).filter(Todo.id == id).first()
	if todo is None:
		raise HTTPException(status_code=404, detail="Todo not found")
     
	for key, value in updated_todo.dict().items():
		setattr(todo, key, value)	
	
	db.commit()
	db.refresh(todo)
	return todo
        
# This is for delete the todo
@app.delete("/todos/{id}")
def delete_tode(id: int, db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == id).first()
    if todo is None:
          raise HTTPException(status_code=404, detail="Todo not found")
    
    db.delete(todo)
    db.commit()
    return {"detail": "Todo deleted successfully"}
            
            