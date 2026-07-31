from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional
import json
import os
import datetime
from uuid import uuid4

app = FastAPI(
    title="Smart Expense Tracker API",
    description="RESTful API for managing personal expenses. Features auto-generated Swagger docs.",
    version="1.0.0"
)

DATA_FILE = "expenses.json"

class ExpenseBase(BaseModel):
    title: str = Field(..., examples=["Groceries"])
    amount: float = Field(..., gt=0, examples=[45.50])
    category: str = Field(..., examples=["Food"])
    date: datetime.date = Field(..., examples=["2026-03-24"])

class Expense(ExpenseBase):
    id: str

def read_data() -> List[dict]:
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return []

def write_data(data: List[dict]):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

@app.post("/expenses", response_model=Expense, status_code=201)
def add_expense(expense: ExpenseBase):
    """Add a new expense to the tracker."""
    data = read_data()
    new_expense = expense.model_dump()
    new_expense['id'] = str(uuid4())
    new_expense['date'] = str(new_expense['date']) 
    data.append(new_expense)
    write_data(data)
    return new_expense

@app.get("/expenses", response_model=List[Expense])
def get_expenses(category: Optional[str] = Query(None, description="Filter by exact category name")):
    """View all expenses, optionally filtered by category."""
    data = read_data()
    if category:
        filtered_data = [e for e in data if e['category'].lower() == category.lower()]
        return filtered_data
    return data

@app.get("/expenses/total")
def get_totals(category: Optional[str] = Query(None, description="Calculate total for a specific category")):
    """Calculate total expenses. Overall by default, or by category if specified."""
    data = read_data()
    if category:
        total = sum(e['amount'] for e in data if e['category'].lower() == category.lower())
        return {"category": category, "total": total}
    
    total = sum(e['amount'] for e in data)
    return {"overall_total": total}

@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: str):
    """Delete an expense by its unique ID."""
    data = read_data()
    new_data = [e for e in data if e['id'] != expense_id]
    
    if len(data) == len(new_data):
        raise HTTPException(status_code=404, detail="Expense not found")
        
    write_data(new_data)
    return {"message": "Expense successfully deleted"}
