from flask import Flask, render_template, request, redirect, url_for, json
from flask_session import Session
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func
from book_class import Book
from helpers import build_master_catalog, enrich_single_book, build_classic_lookup
from catalog_utilis import normalize_genres, normalize_subjects

app = Flask(__name__)
app.config['SESSION_PERMANENT'] = False
app.config['SESSION_TYPE'] = 'filesystem'
Session(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///books.db'
app.config['SQLALCHEMY_ECHO'] = True
db = SQLAlchemy(app)

class BookModel(db.Model):
    __tablename__ = 'books'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False, unique=True)
    author = db.Column(db.String(255), nullable=True, default='unknown')
    year = db.Column(db.String, nullable=True, default='unknown')
    language = db.Column(db.String(100), nullable=True, default='unknown')
    genre = db.Column(db.JSON)
    subjects = db.Column(db.JSON)
    cover_url = db.Column(db.String(500), nullable=True, default='unknown')

    def to_book(self):
        return Book(
            title=self.title,
            author=self.author,
            year=self.year,
            language=self.language,
            genre=list(self.genre or []),
            subjects=list(self.subjects or []),
            cover_url=self.cover_url
        )

    @classmethod
    def from_book(cls, book):
        changer = book.to_dict()
        return cls(
            title=changer['title'] or 'Untitled',
            author=changer['author'] or 'unknown',
            year=str(changer['year']) if changer['year'] and str(changer['year']).isdigit() else 'unknown',
            language=changer['language'] or 'unknown',
            genre=normalize_genres(changer['genre'] or []),
            subjects=normalize_subjects(changer['subjects'] or []),
            cover_url=changer.get('cover_url') or 'unknown'
        )


@app.route('/load_all_books', methods=['GET'])
def load_all_books():
    all_books = build_master_catalog()  # use helpers pipeline
    insert_books_to_db(all_books)
    return f"{len(all_books)} books inserted from all genre files."
 
@app.route('/debug_books', methods=['GET'])
def debug_books():
    try:
        books = BookModel.query.limit(50).all()  # limit to first 50 for debugging
    except Exception as e:
        return f"Error querying books: {e}"
    debug_output = [f"total books in DB: {BookModel.query.count()}"]

    # Show a few samples per genre
    genre_map = {}
    for book in books:
        for genre in (book.genre or []):  # genre is a set
            genre_map.setdefault(genre, []).append(book)

    for genre, genre_books in genre_map.items():
        debug_output.append(f"Genre: {genre} – {len(genre_books)} books")
        for book in genre_books[:5]:
            subjects = ", ".join(book.subjects or []) if book.subjects else "None"
            debug_output.append(
                f"{book.title} by {book.author or 'Unknown'} ({book.year or 'Unknown'}) | Subjects: {subjects}"
            )

    return "<pre>" + "\n".join(debug_output) + "</pre>" 
 
 
def insert_books_to_db(book_list):
    print(f"Inserting {len(book_list)} books into DB...")
    inserted_count = 0
    for book in book_list:
        if not book.title:
            print("Skipping book with no title.")
            continue
        try:
            #merge to avoid duplicates
            db.session.merge(BookModel.from_book(book))
            inserted_count += 1
        except Exception as e:
            print(f"Error inserting {book.title}: {e}")
            db.session.rollback()
            continue
    try:
        db.session.commit()
        print(f"Inserted {inserted_count} books.")
    except Exception as e:
        print(f"Error committing to DB: {e}")


@app.route('/books', methods=['GET'])
def list_books():
    page = request.args.get('page', 1, type=int)
    per_page = 12

    # Normalize query params
    genre_query = request.args.get('genre', '').strip().lower()
    author_query = request.args.get('author', '').strip().lower()
    language_query = request.args.get('language', '').strip().lower()
    subject_query = request.args.get('subject', '').strip().lower()

    # Base query for simple string fields
    query = BookModel.query
    if author_query:
        query = query.filter(func.lower(BookModel.author).like(f"%{author_query}%"))
    if language_query:
        query = query.filter(func.lower(BookModel.language) == language_query)

    # Fetch results from DB
    results = query.all()

    # Filter JSON fields in Python
    if genre_query:
        results = [b for b in results if any(genre_query in g.lower() for g in (b.genre or []))]
    if subject_query:
        results = [b for b in results if any(subject_query in s.lower() for s in (b.subjects or []))]

    # Manual pagination
    total = len(results)
    start = (page - 1) * per_page
    end = start + per_page
    paginated_books = results[start:end]
    total_pages = (total + per_page - 1) // per_page  # ceiling division

    return render_template(
        'books.html',
        books=paginated_books,
        page=page,
        total_pages=total_pages,
        selected_genre=genre_query,
        selected_author=author_query,
        selected_language=language_query,
        selected_subject=subject_query,
        max=max,
        min=min
    )
    

@app.route('/')
def index():
    
    return render_template('index.html')

@app.route('/search', methods=['GET'])
def search():
    title_query   = request.args.get('title', '').strip().lower()
    author_query  = request.args.get('author', '').strip().lower()
    genre_query   = request.args.get('genre', '').strip().lower()
    language_query = request.args.get('language', '').strip().lower()
    subject_query = request.args.get('subject', '').strip().lower()

    query = BookModel.query
    if title_query:
        query = query.filter(func.lower(BookModel.title).like(f"%{title_query}%"))
    if author_query:
        query = query.filter(func.lower(BookModel.author).like(f"%{author_query}%"))
    if language_query:
        query = query.filter(func.lower(BookModel.language) == language_query)

    # Get results from DB
    results = query.all()

    # Filter JSON fields in Python
    if genre_query:
        results = [b for b in results if any(genre_query in g.lower() for g in (b.genre or []))]
    if subject_query:
        results = [b for b in results if any(subject_query in s.lower() for s in (b.subjects or []))]

    return render_template(
        'search.html',
        results=results,
        title=title_query,
        author=author_query,
        language=language_query,
        genre=genre_query,
        subject=subject_query
    )


    

@app.route('/authors')
def authors():
    # Get the selected letter from query string, default to None
    letter = request.args.get('letter', None)
    authors_query = BookModel.query.with_entities(BookModel.author).distinct()

    if letter:
        # Case-insensitive filter: first character of author name
        authors_query = authors_query.filter(func.substr(func.lower(BookModel.author), 1, 1) == letter.lower())

    authors = [a[0] for a in authors_query.all() if a[0] and a[0] != 'unknown']

    return render_template(
        'authors.html',
        authors=sorted(authors),
        selected_letter=letter
    )


@app.route('/author/<author>')
def books_by_author(author):
    # Optional: add pagination if you expect many books per author
    page = request.args.get('page', 1, type=int)
    per_page = 12

    pagination = BookModel.query.filter(BookModel.author == author).paginate(
        page=page, per_page=per_page, error_out=False
    )
    books = pagination.items

    return render_template(
        'books.html',
        books=books,
        page=page,
        total_pages=pagination.pages,
        selected_author=author
    )


@app.route('/categories')
def categories():
    raw_genres = db.session.query(BookModel.genre).distinct().all()
    raw_subjects = db.session.query(BookModel.subjects).distinct().all()

    genres = normalize_genres([g for row in raw_genres for g in (row[0] or [])])
    subjects = normalize_subjects([s for row in raw_subjects for s in (row[0] or [])])

    return render_template('categories.html',
                           genres=genres,
                           subjects=subjects)



@app.route('/languages')
def languages():
    # Query distinct languages from the DB
    raw_languages = db.session.query(BookModel.language).distinct().all()

    # Flatten, remove None, and deduplicate
    languages = sorted({l[0] for l in raw_languages if l[0]})

    return render_template('languages.html', languages=languages)
    



     
        
if __name__ == '__main__':
    app.run(debug=True)