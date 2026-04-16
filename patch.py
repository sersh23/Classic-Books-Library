from project import app, db, BookModel  # import your app's db and model

def list_unknowns():
    """List books with unresolved fields."""
    results = BookModel.query.filter(
        (BookModel.title == 'unknown') |
        (BookModel.author == 'unknown') |
        (BookModel.year == '0') |
        (BookModel.language == 'unknown') |
        (BookModel.genre == 'unknown') |        # if stored as string
        (BookModel.subjects == 'unknown') |     # use plural if that's the column name
        (BookModel.cover_url == 'unknown')
    ).all()

    for book in results:
        print(f"[{book.id}] {book.title} | Author: {book.author} | Year: {book.year} | "
              f"Language: {book.language} | Genre: {book.genre} | Subjects: {book.subjects} | "
              f"Cover URL: {book.cover_url}")

    return results

def patch_book(book_id, field, new_value):
    """Update a single field for a book."""
    book = db.session.get(BookModel, book_id)  # modern API
    if not book:
        print(f"No book found with id {book_id}")
        return
    setattr(book, field, new_value)
    db.session.commit()
    print(f"Updated {book.title}: {field} → {new_value}")

if __name__ == "__main__":
    
    with app.app_context():
        unresolved = list_unknowns()

        while True:
            choice = input("Enter book ID to patch (or 'q' to quit): ").strip()
            if choice.lower() == 'q':
                break
            if not choice.isdigit():
                print("Please enter a numeric ID.")
                continue

            book_id = int(choice)
            field = input("Which field to update? (title/author/year/language/genre/subjects/cover_url): ").strip().lower()
            if field not in ["title", "author", "year", "language", "genre", "subjects", "cover_url"]:
                print("Invalid field.")
                continue

            if field in ["genre", "subjects"]:
                # turn comma-separated input into a list
                new_value = [v.strip() for v in input(f"Enter new values for {field} (comma-separated): ").split(",")]
            else:
                new_value = input(f"Enter new value for {field}: ").strip()

            patch_book(book_id, field, new_value)