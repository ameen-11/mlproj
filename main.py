from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI()
app.get("/")
def read_root():
    return {"Hello": "World"}
# 1. Define a Pydantic model for the Book object
# This defines the structure and data types for our book data.
class Book(BaseModel):
    id: int
    title: str
    author: str
    year: int

# In-memory "database" to store our book data for this example
# In a real application, you'd connect to a persistent database (SQL, NoSQL, etc.)
books_db: List[Book] = [
    Book(id=1, title="The Lord of the Rings", author="J.R.R. Tolkien", year=1954),
    Book(id=2, title="Pride and Prejudice", author="Jane Austen", year=1813),
    Book(id=3, title="To Kill a Mockingbird", author="Harper Lee", year=1960),
]

# 2. Define an endpoint to retrieve all books (GET operation)
@app.get("/books/", response_model=List[Book])
async def get_all_books(skip: int = 0, limit: int = 10, search: Optional[str] = None):
    """
    Retrieve a list of all books, with optional pagination and search filtering.
    - **skip**: Number of items to skip (for pagination).
    - **limit**: Maximum number of items to return (for pagination).
    - **search**:  Optional search string to filter books by title or author.
    """
    filtered_books = books_db
    if search:
        filtered_books = [
            book for book in books_db 
            if search.lower() in book.title.lower() or search.lower() in book.author.lower()
        ]
    return filtered_books[skip : skip + limit]

# 3. Define an endpoint to retrieve a specific book by ID (GET operation with path parameter)
@app.get("/books/{book_id}", response_model=Book)
async def get_book_by_id(book_id: int):
    """
    Retrieve a single book by its ID.
    - **book_id**: The ID of the book to retrieve.
    """
    for book in books_db:
        if book.id == book_id:
            return book
    raise HTTPException(status_code=404, detail="Book not found")

# 4. Define an endpoint to add a new book (POST operation with request body and Pydantic model validation)
@app.post("/books/", response_model=Book)
async def create_book(book: Book):
    """
    Create a new book.
    - **book**: The Book object to create (defined by our Pydantic model).
    """
    books_db.append(book)
    return book

# 5. Define an endpoint to update an existing book (PUT operation with path parameter and request body)
@app.put("/books/{book_id}", response_model=Book)
async def update_book(book_id: int, updated_book: Book):
    """
    Update an existing book by its ID.
    - **book_id**: The ID of the book to update.
    - **updated_book**: The updated Book object.
    """
    for index, book in enumerate(books_db):
        if book.id == book_id:
            books_db[index] = updated_book
            return updated_book
    raise HTTPException(status_code=404, detail="Book not found")

# 6. Define an endpoint to delete a book (DELETE operation with path parameter)
@app.delete("/books/{book_id}", response_model=dict)
async def delete_book(book_id: int):
    """
    Delete a book by its ID.
    - **book_id**: The ID of the book to delete.
    """
    for index, book in enumerate(books_db):
        if book.id == book_id:
            del books_db[index]
            return {"message": "Book deleted successfully"}
    raise HTTPException(status_code=404, detail="Book not found")