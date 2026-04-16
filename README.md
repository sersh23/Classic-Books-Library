# Classic Books Library

#### Video Demo: <https://youtu.be/cKc06hTn5Y8>

#### Description:

The Classic Books Library project is a web application designed to catalog, normalize, and present a collection of books with enriched
metadata, all metadata on these books go according to their first edition. It provides users with the ability to browse by author,
genre, language, and subject, as well as search across multiple fields. The project emphasizes clean data handling, accessibility, and
a polished user interface built with Bootstrap and custom CSS.
It is both a technical exercise in backend consistency and a frontend design project focused on usability and clarity.

## Project Overview

The project began with a simple idea and a few csv files with book titles. I created backend files to sort and deduplicate the contents
of the csv files, those files get formatted according to the specifications I wanted from them. Those files were then enriched by a
master builder pipeline that handled all the unknown data I had from the csv files since many new headers were included: languages,
subjects, genres, a book cover. All enriched data was written onto the books.db database.
The backend is written in Python, with helper functions ensuring that genres and subjects are always treated as sets internally, while
stored as lists in JSON for persistence. The frontend templates are built with Jinja2 and extend a common `layout.html` base, ensuring
consistent navigation, styling, and accessibility across all pages. Custom SCSS/CSS provides a modern look and responsive design,
particularly for the homepage section and book cards.

The project is called classic books library even though there are books that are not considered classics and there are some modern
books but at the heart of it, its comprised of classic books.
This project was developed with iterative refinement, guided by careful review of each template and stylesheet. Design choices were
debated and adjusted to balance clarity, accessibility, and aesthetics. For example, the decision to keep “Author” and “Language”
singular in the navbar was a stylistic choice, even though plural forms might be more conventional. Similarly, subjects are displayed
as metadata but not exposed as a filter, reflecting a conscious decision to keep the search form focused on the most useful fields.

## File Structure and Purpose

### `layout.html`

This is the base template that defines the overall structure of the site. It includes the navigation bar, footer, and Bootstrap  
integration. The navbar provides quick links to authors, languages, and categories, as well as a search form. The footer is styled
consistently and now includes accessibility improvements such as `role="contentinfo"`. The `main` block is conditionally wrapped in a
container, ensuring consistent spacing across pages.

### `index.html`

The homepage template introduces users to the Classic Book library. It features a welcoming heading, a background image, and a
prominent “Browse All Books” button. The hero is centered both vertically and horizontally, with a dark overlay to ensure text
readability. Design debates here included whether to use an `<img>` tag or a CSS `background-image`; with a hero section the earlier was
chosen for cleaner layering and easier maintenance and workability.

### `search.html`

This template provides the advanced search form. Users can filter by title, author, genre, and language. Results are displayed as  
Bootstrap cards, with badges for genres and subjects. Accessibility improvements include labels for each input and the potential for
descriptive placeholders. The decision not to include subject filtering was deliberate, keeping the form streamlined while still
displaying subjects as metadata in results.

### `books.html`

This template lists books based on filters or shows all books. It uses a responsive grid of cards, each with a cover image, title, and
metadata. Pagination is implemented with “First,” “Previous,” “Next,” and “Last” links, and was improved to preserve query parameters
so filters are not lost when navigating pages. The card design was polished with hover effects and consistent alt text for images. A
debate here was whether to crop covers uniformly or allow flexible sizing; ultimately, a fixed height was kept for consistency, with
`object-fit` ensuring covers remain visually appealing.

### `authors.html`

This page lists authors alphabetically, with an A–Z filter at the top. Each author links to their books, and unknown authors were
patched out of the dataset. Accessibility improvements include adding `aria-label` attributes to clarify that links lead to books by
the given author. The empty state message was moved outside the list group for cleaner structure.

### `categories.html`

This template allows browsing by genre and subject. Genres are displayed as primary buttons, subjects as secondary. Subject filtering  
may not have been a priority in search but in categories there is an entire array of buttons with various subjects. Accessibility
improvements include labeling button groups and ensuring spacing prevents crowding when many categories exist.

### `languages.html`

This page lists all available languages, each linking to books in that language. With all languages patched, there are no unknowns.  
Accessibility improvements include labeling the list group and links. An optional explanatory line could be added for consistency with
other browsing templates. As the library grows optional languages may be included.

### `styles.css`

The stylesheet defines the visual identity of the site. Variables centralize colors, fonts, and shadows. The homepage uses flexbox
centering, a dark overlay, and text shadow for readability. Cards are styled with rounded corners, shadows, and hover lift effects. The
grid system was renamed to avoid conflict with Bootstrap. Responsive adjustments ensure usability on mobile devices. A debated choice
was whether to use `object-fit: cover` or `contain` for book covers; `cover` was chosen for uniformity, with the option to adjust for
unusual aspect ratios.

## Design Choices and Debates

Several design decisions were made deliberately after weighing alternatives:

- **Navbar wording**: “Author” and “Language” were kept singular for stylistic reasons, even though plural might be clearer.
- **Subjects**: Displayed as metadata but not exposed as filters, to keep the search form focused.
- **Homepage hero**: Attempted to implement it several times but failed, I chose the simple approach for uniformity
- **Card images**: Fixed height chosen for uniformity, with `object-fit` ensuring covers remain visually consistent.
- **Accessibility**: ARIA roles and labels were added across templates to improve screen reader navigation.

These choices reflect a balance between usability, aesthetics, and maintainability.

## Copilot Assistance

This project was developed with the assistance of Microsoft Copilot, which provided detailed reviews of each file, identified
inconsistencies, and suggested accessibility and layout improvements. Copilot helped consolidate patch lists, highlight redundant
backend logic, and propose exact code replacements. It also guided debates on design choices, such as whether to expose subject
filtering, how to handle homepage centering, and how to preserve query parameters in pagination. The collaborative process ensured that
the final project is robust, accessible, and visually polished.

## Conclusion

The Classic Books Library is a complete cataloging application that demonstrates careful backend normalization, thoughtful frontend
design, and modern styling. With “unknowns” patched, the dataset is clean and reliable. The templates provide multiple browsing paths,
the search form is powerful yet streamlined, and the homepage offers a welcoming entry point. The CSS ties everything together with a
professional look. This README documents the project thoroughly, reflecting both the technical implementation and the design philosophy
behind it.
