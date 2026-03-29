from fastapi import FastAPI
from pydantic import BaseModel, Field
from typing import Optional, List

app = FastAPI()

# ---------------- DATA ----------------
books = []

# ---------------- MODELS ----------------
class Book(BaseModel):
    title: str = Field(..., min_length=2)
    author: str
    price: int = Field(..., gt=0)
    available: bool

# ---------------- HELPER ----------------
def find_book(book_id: int):
    for b in books:
        if b["id"] == book_id:
            return b
    return None

# ---------------- CRUD ----------------

# 1. Add Book
@app.post("/books")
def add_book(book: Book):
    for b in books:
        if b["title"].lower() == book.title.lower():
            return {"error": "Book already exists"}

    new_book = book.dict()
    new_book["id"] = len(books) + 1
    books.append(new_book)

    return {"message": "Book added", "book": new_book}

# 2. Get All Books
@app.get("/books")
def get_books():
    return {"total": len(books), "books": books}

# 3. Get Book by ID
@app.get("/books/{book_id}")
def get_book(book_id: int):
    book = find_book(book_id)
    if book:
        return book
    return {"error": "Book not found"}

# 4. Update Book
@app.put("/books/{book_id}")
def update_book(book_id: int, price: Optional[int] = None, available: Optional[bool] = None):
    book = find_book(book_id)
    if not book:
        return {"error": "Book not found"}

    if price is not None:
        book["price"] = price
    if available is not None:
        book["available"] = available

    return {"message": "Updated", "book": book}

# 5. Delete Book
@app.delete("/books/{book_id}")
def delete_book(book_id: int):
    book = find_book(book_id)
    if not book:
        return {"error": "Book not found"}

    books.remove(book)
    return {"message": f"Book '{book['title']}' deleted"}

# ---------------- SEARCH ----------------

# 6. Search by title
@app.get("/books/search")
def search_books(title: str):
    return [b for b in books if title.lower() in b["title"].lower()]

# 7. Filter by price
@app.get("/books/filter")
def filter_books(min_price: Optional[int] = None, max_price: Optional[int] = None):
    result = books
    if min_price:
        result = [b for b in result if b["price"] >= min_price]
    if max_price:
        result = [b for b in result if b["price"] <= max_price]
    return result

# ---------------- SORTING ----------------

# 8. Sort books
@app.get("/books/sort")
def sort_books(order: str = "asc"):
    return sorted(books, key=lambda x: x["price"], reverse=(order=="desc"))

# ---------------- PAGINATION ----------------

# 9. Pagination
@app.get("/books/page")
def paginate(page: int = 1, limit: int = 2):
    start = (page - 1) * limit
    end = start + limit
    return books[start:end]

# ---------------- SUMMARY ----------------

# 10. Summary
@app.get("/books/summary")
def summary():
    total = len(books)
    available = len([b for b in books if b["available"]])
    unavailable = total - available

    if not books:
        return {"message": "No books"}

    expensive = max(books, key=lambda x: x["price"])
    cheap = min(books, key=lambda x: x["price"])

    return {
        "total_books": total,
        "available": available,
        "unavailable": unavailable,
        "most_expensive": {"title": expensive["title"], "price": expensive["price"]},
        "cheapest": {"title": cheap["title"], "price": cheap["price"]}
    }

# ---------------- ADVANCED ----------------

# 11. Get books by author
@app.get("/books/author/{author}")
def get_by_author(author: str):
    return [b for b in books if b["author"].lower() == author.lower()]

# 12. Toggle availability
@app.patch("/books/{book_id}/toggle")
def toggle(book_id: int):
    book = find_book(book_id)
    if not book:
        return {"error": "Book not found"}

    book["available"] = not book["available"]
    return book

# 13. Bulk add books
@app.post("/books/bulk")
def bulk_add(data: List[Book]):
    added = []
    for book in data:
        new_book = book.dict()
        new_book["id"] = len(books) + 1
        books.append(new_book)
        added.append(new_book)

    return {"added": added}

# 14. Count available books
@app.get("/books/count")
def count_available():
    return {"available_books": len([b for b in books if b["available"]])}

# 15. Delete all books
@app.delete("/books")
def delete_all():
    books.clear()
    return {"message": "All books deleted"}