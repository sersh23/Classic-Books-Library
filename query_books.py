from project import app, db, BookModel  # import your app's db and model

def get_book_by_id(book_id):
    """Get detailed information about a specific book by ID."""
    book = db.session.get(BookModel, book_id)
    if not book:
        print(f"No book found with id {book_id}")
        return None
    print(f"ID: {book.id}")
    print(f"Title: {book.title}")
    print(f"Author: {book.author}")
    print(f"Year: {book.year}")
    print(f"Language: {book.language}")
    print(f"Genre: {book.genre}")
    print(f"Subjects: {book.subjects}")
    print(f"Cover URL: {book.cover_url}")
    return book

def search_books_by_title(title_query):
    """Search books by title (case-insensitive partial match)."""
    results = BookModel.query.filter(BookModel.title.ilike(f'%{title_query}%')).all()
    if not results:
        print("No books found with that title.")
        return []
    print(f"Found {len(results)} book(s):")
    for book in results:
        print(f"[{book.id}] {book.title} by {book.author} ({book.year})")
    return results

def search_books_by_author(author_query):
    """Search books by author (case-insensitive partial match)."""
    results = BookModel.query.filter(BookModel.author.ilike(f'%{author_query}%')).all()
    if not results:
        print("No books found with that author.")
        return []
    print(f"Found {len(results)} book(s):")
    for book in results:
        print(f"[{book.id}] {book.title} by {book.author} ({book.year})")
    return results

def list_books_by_genre(genre_query):
    """List books that contain a specific genre."""
    results = BookModel.query.filter(BookModel.genre.contains(genre_query)).all()
    # If genre is a JSON array column, use:
    # results = BookModel.query.filter(BookModel.genre.any(genre_query)).all()
    if not results:
        print(f"No books found with genre '{genre_query}'.")
        return []
    print(f"Found {len(results)} book(s) with genre '{genre_query}':")
    for book in results:
        print(f"[{book.id}] {book.title} by {book.author} ({book.year})")
    return results

def list_books_by_language(language_query):
    """List books by language (case-insensitive partial match)."""
    results = BookModel.query.filter(BookModel.language.ilike(f'%{language_query}%')).all()
    if not results:
        print(f"No books found with language '{language_query}'.")
        return []
    print(f"Found {len(results)} book(s) with language '{language_query}':")
    for book in results:
        print(f"[{book.id}] {book.title} by {book.author} ({book.year}) - {book.language}")
    return results

def delete_book_by_id(book_id):
    """Delete a book by ID."""
    book = db.session.get(BookModel, book_id)
    if not book:
        print(f"No book found with id {book_id}")
        return False
    db.session.delete(book)
    db.session.commit()
    print(f"Book with id {book_id} deleted.")
    return True



if __name__ == "__main__":
    with app.app_context():
        while True:
            print("\nDatabase Query Options:")
            print("1. Get book by ID")
            print("2. Search books by title")
            print("3. Search books by author")
            print("4. List books by genre")
            print("5. List books by language")
            print("6. Delete book by ID")
            print("q. Quit")
            choice = input("Choose an option: ").strip().lower()
            
            if choice == '1':
                book_id_input = input("Enter book ID: ").strip()
                if not book_id_input.isdigit():
                    print("Please enter a numeric ID.")
                    continue
                get_book_by_id(int(book_id_input))
            elif choice == '2':
                query = input("Enter title query: ").strip()
                search_books_by_title(query)
            elif choice == '3':
                query = input("Enter author query: ").strip()
                search_books_by_author(query)
            elif choice == '4':
                query = input("Enter genre: ").strip()
                list_books_by_genre(query)
            elif choice == '5':
                query = input("Enter language: ").strip()
                list_books_by_language(query)
            elif choice == '6':
                book_id_input = input("Enter book ID to delete: ").strip()
                if not book_id_input.isdigit():
                    print("Please enter a numeric ID.")
                    continue
                delete_book_by_id(int(book_id_input))
            elif choice == 'q':
                break
            else:
                print("Invalid choice. Please try again.")