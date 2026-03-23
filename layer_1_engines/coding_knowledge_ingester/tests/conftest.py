"""Shared fixtures for CKI tests."""
import os
import pytest


SIMPLE_PY = '''\
"""A simple module for testing."""
import os
import json
from typing import List, Optional
from dataclasses import dataclass

@dataclass
class Config:
    """Application configuration."""
    name: str
    debug: bool = False
    tags: List[str] = None

    def __post_init__(self):
        if not self.name:
            raise ValueError("name required")

def load_config(path: str) -> Config:
    """Load a config from a JSON file."""
    with open(path) as f:
        data = json.load(f)
    return Config(**data)

async def fetch_data(url: str, timeout: int = 30) -> Optional[dict]:
    """Async fetch with timeout."""
    import asyncio
    await asyncio.sleep(0)
    return {"url": url, "timeout": timeout}

def _private_helper(x: int, y: int = 0) -> int:
    if x > 0:
        return x + y
    return y
'''

FASTAPI_PY = '''\
from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

class Item(BaseModel):
    name: str
    price: float

class ItemResponse(BaseModel):
    id: int
    item: Item

@router.get("/items/{item_id}")
async def get_item(item_id: int) -> ItemResponse:
    """Get an item by ID."""
    return ItemResponse(id=item_id, item=Item(name="test", price=9.99))

@router.post("/items")
async def create_item(item: Item) -> ItemResponse:
    return ItemResponse(id=1, item=item)
'''

TEST_PY = '''\
import pytest

@pytest.fixture
def sample_data():
    return {"key": "value"}

class TestMyModule:
    def test_basic(self, sample_data):
        assert sample_data["key"] == "value"

    @pytest.mark.parametrize("n", [1, 2, 3])
    def test_parametrized(self, n):
        assert n > 0
'''

JS_SOURCE = '''\
const express = require('express');
const router = express.Router();

class UserService {
  constructor(db) {
    this.db = db;
  }

  async findById(id) {
    return this.db.users.find(u => u.id === id);
  }
}

async function processPayment(amount, currency) {
  const result = await stripe.charges.create({ amount, currency });
  return result;
}

router.get('/users/:id', async (req, res, next) => {
  try {
    const user = await userService.findById(req.params.id);
    res.json({ user });
  } catch (e) {
    next(e);
  }
});

module.exports = router;
'''

SQL_SOURCE = '''\
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    total DECIMAL(10, 2),
    status VARCHAR(50)
);

CREATE OR REPLACE FUNCTION get_user_orders(p_user_id INTEGER)
RETURNS TABLE(order_id INTEGER, total DECIMAL)
AS $$
BEGIN
    RETURN QUERY SELECT id, total FROM orders WHERE user_id = p_user_id;
END;
$$ LANGUAGE plpgsql;
'''

PDF_TEXT_WITH_FENCES = """\
Chapter 3: FastAPI Basics

Here is a basic example of a FastAPI application:

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.get("/items/{item_id}")
async def read_item(item_id: int):
    return {"item_id": item_id}
```

Another example with POST:

```python
from pydantic import BaseModel

class Item(BaseModel):
    name: str
    price: float

@app.post("/items/")
async def create_item(item: Item):
    return item
```
"""

PDF_TEXT_HEURISTIC = """\
Chapter 4: Writing Clean Python

The following code demonstrates proper use of type hints:

    def process_items(items: list[str], max_count: int = 10) -> list[str]:
        result = []
        for item in items:
            if len(result) >= max_count:
                break
            result.append(item.strip())
        return result

    class DataProcessor:
        def __init__(self, config: dict):
            self.config = config

        def run(self, data: list) -> dict:
            return {"processed": len(data)}
"""


@pytest.fixture
def simple_py():
    return SIMPLE_PY

@pytest.fixture
def fastapi_py():
    return FASTAPI_PY

@pytest.fixture
def test_py():
    return TEST_PY

@pytest.fixture
def js_source():
    return JS_SOURCE

@pytest.fixture
def sql_source():
    return SQL_SOURCE

@pytest.fixture
def pdf_with_fences():
    return PDF_TEXT_WITH_FENCES

@pytest.fixture
def pdf_heuristic():
    return PDF_TEXT_HEURISTIC

@pytest.fixture
def cki():
    from layer_1_engines.coding_knowledge_ingester import CodingKnowledgeIngester
    return CodingKnowledgeIngester()
