from typing import List
from .models import SkillPost
from django.contrib.auth import get_user_model

try:
    # Optional: if scikit-learn is installed
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN = True
except Exception:
    SKLEARN = False

def _doc(p: SkillPost) -> str:
    return " ".join(filter(None, [p.title, p.tags, p.description, p.location]))

def recommend_matches_for_user(user, top_k: int = 10) -> List[SkillPost]:
    """If user posts offers, match to others' wants, and vice versa."""
    mine = SkillPost.objects.filter(owner=user)
    if not mine.exists():
        # Fallback: show latest opposite-kind posts
        return list(SkillPost.objects.exclude(owner=user)[:top_k])

    my_kinds = set(mine.values_list("kind", flat=True))
    # If I have both kinds, prioritize wants->offers and offers->wants by mixing
    target_kind = "offer" if "want" in my_kinds else "want"
    candidates = SkillPost.objects.exclude(owner=user).filter(kind=target_kind)

    if not SKLEARN:
        # basic fallback: keyword overlap scoring
        my_text = " ".join(_doc(p) for p in mine).lower()
        def score(p):
            words = set(my_text.split())
            return len(words.intersection(set(_doc(p).lower().split())))
        ranked = sorted(candidates, key=score, reverse=True)
        return ranked[:top_k]

    # TF-IDF cosine
    docs = [_doc(p) for p in candidates]
    my_doc = " ".join(_doc(p) for p in mine)
    vectorizer = TfidfVectorizer(stop_words="english")
    X = vectorizer.fit_transform(docs + [my_doc])
    sim = cosine_similarity(X[-1], X[:-1]).flatten()
    ranked_idx = sim.argsort()[::-1][:top_k]
    id_list = [candidates[i].id for i in ranked_idx]
    # preserve order
    posts = list(candidates.filter(id__in=id_list))
    posts.sort(key=lambda p: id_list.index(p.id))
    return posts
