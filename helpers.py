import csv
import re
import requests
import time
from book_class import Book, normalize_title, parse_books
from catalog_utilis import normalize_genres, normalize_subjects

genre_files = {
    "Children": "children_books.csv",
    "Fantasy": "fantasy_books.csv",
    "Horror": "horror_books.csv",
    "Romance": "romance_books.csv",
    "Science Fiction": "science_fiction_books.csv",
    "Classic": "classic_books.csv"
}


subject_map = {
    "children": ["juvenile", "children", "young adult"],
    "fantasy": ["fantasy", "magic", "myth"],
    "horror": ["horror", "ghost", "supernatural"],
    "romance": ["romance", "love story"],
    "science fiction": ["science fiction", "sci-fi", "space"],
    "classic": ["classic", "literature"]
}


def infer_genres_from_subjects(subjects):
    genres = set()
    for g, keywords in subject_map.items():
        if any(kw in s.lower() for s in subjects for kw in keywords):
            genres.add(g)
    return genres


def merge_books(book_list):
    merged = {}
    for book in book_list:
        key = normalize_title(book.title)
        if key not in merged:
            merged[key] = book
        else:
            existing = merged[key]
            existing.genre |= book.genre # |= means to merge sets
            existing.subjects |= book.subjects
            
            if existing.author in (None, "unknown") and book.author not in (None, "unknown"):
                existing.author = book.author
            if existing.year in (None, "unknown") and book.year not in (None, "unknown"):
                existing.year = book.year
            if existing.language in (None, "unknown") and book.language not in (None, "unknown"):
                existing.language = book.language
    #keep genres & subjects as sets
    return list(merged.values())


def build_classic_lookup(filename="classic_books.csv"):
    lookup = {}
    try:
        with open(filename, encoding="utf-8") as f:
            reader = csv.reader(f)
            for row in reader:
                if row and len(row) > 1:
                    raw = row[1].strip()
                    # Title by Author (Year)
                    match = re.match(r'(.+?) by (.+?) \((.+?)\)', raw)
                    if match:
                        title, author, year = match.groups()
                        lookup[normalize_title(title)] = {"author": author.strip(), "year": year.strip()}
                    else:
                        # Title by Author
                        match = re.match(r'(.+?) by (.+?)$', raw)
                        if match:
                            title, author = match.groups()
                            lookup[normalize_title(title)] = {"author": author.strip(), "year": None}
                        else:
                            # Title only
                            lookup[normalize_title(raw)] = {"author": None, "year": None}
    except FileNotFoundError:
        print(f"Classic file '{filename}' not found.")
    return lookup


def build_master_catalog(do_enrich=False):
    # Step 1: load all books
    master = []
    for genre, filename in genre_files.items():
        try:
            books = parse_books(filename, genre=genre)
            for book in books:
                book.genre.add(genre)
            master.extend(books)
        except Exception as e:
            print(f"Error parsing '{filename}': {e}")
    print(f"Loaded {len(master)} books from all genre files.")
    
    # Step 2: merge duplicates
    books = merge_books(master)
    
    # Step 2.5: normalize genres/subjects once, centrally
    for book in books:
        book.genre = normalize_genres(book.genre)
        book.subjects = normalize_subjects(book.subjects)



    # Step 3: enrich with classics
    classic_lookup = build_classic_lookup()

    # Step 4: enrich with OpenLibrary
    if do_enrich:
        books = enrich_bookdata(books, classic_lookup, delay=0.5)
    
    #show final merged books
    print(f"Total unique books: {len(books)}")
    for sample in books[:10]:  # show first 10
        subjects = ", ".join(sample.subjects) if sample.subjects else "None"
        genres = ", ".join(sorted(sample.genre)) if sample.genre else "None"
        print(
            f"{sample.title} by {sample.author or 'Unknown'} "
            f"({sample.year or 'Unknown'}) | Genres: {genres} | Subjects: {subjects} "
            f"| Cover: {sample.cover_url or 'None'} | Language: {sample.language or 'None'}"
        )


    return books


def enrich_single_book(book, classic_lookup=None):
    """Enrich a Book object using OpenLibrary and classic lookup."""
    key = normalize_title(book.title)

    # Try OpenLibrary first
    try:
        docs = safe_openlibrary_request(book.title)
    except Exception as e:
        print(f"OpenLibrary request failed for '{book.title}': {e}")
        docs = []
        
        
    if docs:
        try:
            chosen = next(
                (doc for doc in docs if normalize_title(doc.get('title', '')) == key),
                docs[0]
            )

            if chosen:
                if (not book.author or book.author == "unknown") and 'author_name' in chosen:
                    book.author = ', '.join(chosen['author_name'])
                if (not book.year or book.year == "unknown") and 'first_publish_year' in chosen:
                    book.year = chosen['first_publish_year']
                if (not book.language or book.language == "unknown") and 'language' in chosen:
                    lang_map = {
                        'eng': 'English',
                        'fre': 'French',
                        'ger': 'German',
                        'spa': 'Spanish',
                        'ita': 'Italian',
                        'rus': 'Russian',
                        'jpn': 'Japanese',
                        'chi': 'Chinese'
                    }
                    book.language = lang_map.get(chosen['language'][0], 'unknown')
                if not book.subjects and 'subject' in chosen:
                    book.subjects = set(chosen['subject'])
                if 'cover_i' in chosen:
                    book.cover_url = f"https://covers.openlibrary.org/b/id/{chosen['cover_i']}-L.jpg"
                elif not book.cover_url or book.cover_url in (None, "unknown"):
                    book.cover_url = "unknown"


                inferred_genres = infer_genres_from_subjects(book.subjects)
                book.genre |= inferred_genres
        except Exception as e:
            print(f"Error processing OpenLibrary data for '{book.title}': {e}")

    # Fallback to classic lookup
    if classic_lookup and key in classic_lookup:
        meta = classic_lookup[key]
        if meta.get("author") and (not book.author or book.author == "unknown"):
            book.author = meta["author"]
        if meta.get("year") and (not book.year or book.year == "unknown"):
            book.year = meta["year"]
        book.genre |= {"Classic"}

    return book

# Enrich a list of Book objects with optional delay
def enrich_bookdata(book_list, classic_lookup, delay=0.5):
    enriched_books = []
    for book in book_list:
        enriched_books.append(enrich_single_book(book, classic_lookup))
        if delay > 0:
            time.sleep(delay)  # Respect API rate limits
    return enriched_books


def safe_openlibrary_request(title, retries=3, delay=2):
    for attempt in range(retries):
        try:
            response = requests.get(
                "https://openlibrary.org/search.json",
                params={"title": title},
                timeout=10
            )
            response.raise_for_status()
            return response.json().get("docs", [])
        except requests.exceptions.HTTPError as e:
            if response.status_code == 503 and attempt < retries - 1:
                time.sleep(delay)
                continue
            raise
    return []

