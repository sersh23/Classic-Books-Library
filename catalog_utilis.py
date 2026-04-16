# catalog_utils.py

def normalize_list(values):
    """Deduplicate, strip, and sort a list of strings."""
    return sorted(set(v.strip() for v in values if v and v != 'unknown'))

def normalize_genres(genres):
    return normalize_list(genres)

def normalize_subjects(subjects):
    return normalize_list(subjects)