import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def split_into_chunks(text: str, max_words: int = 80) -> list[str]:
    """Split the document into passages of roughly max_words each."""
    sentences = re.split(r"(?<=[.!?])\s+|\n\s*\n", text)
    chunks, current, count = [], [], 0

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
        words = len(sentence.split())
        if count + words > max_words and current:
            chunks.append(" ".join(current))
            current, count = [], 0
        current.append(sentence)
        count += words

    if current:
        chunks.append(" ".join(current))
    return chunks


def find_relevant_chunks(text: str, prompt: str, top_k: int = 3) -> list[dict]:
    """Return the passages most similar to the prompt, using TF-IDF and cosine similarity."""
    chunks = split_into_chunks(text)
    if not chunks:
        return []

    vectorizer = TfidfVectorizer(stop_words="english")
    matrix = vectorizer.fit_transform(chunks + [prompt])

    # The last row is the prompt; the others are the chunks.
    scores = cosine_similarity(matrix[-1], matrix[:-1]).flatten()
    best = scores.argsort()[::-1][:top_k]

    return [
        {"text": chunks[i], "score": round(float(scores[i]), 3)}
        for i in best
        if scores[i] > 0
    ]