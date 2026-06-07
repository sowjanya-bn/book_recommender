from shelfsense.dataset import load_books
from shelfsense.models import Filters, RecommendationRequest
from shelfsense.recommender import RecommendationService


def test_recommendations_exclude_liked_books():
    service = RecommendationService(load_books())
    response = service.recommend(
        RecommendationRequest(
            liked_books=["Piranesi"],
            taste_note="dreamlike mystery and strange architecture",
            top_n=5,
        )
    )

    assert response
    assert all(recommendation.title != "Piranesi" for recommendation in response)


def test_recommendations_respect_genre_filter():
    service = RecommendationService(load_books())
    response = service.recommend(
        RecommendationRequest(
            liked_books=["Never Let Me Go"],
            taste_note="quiet emotional speculative fiction",
            filters=Filters(genre=["speculative fiction"]),
            top_n=5,
        )
    )

    assert response
    assert all("speculative fiction" in recommendation.genres for recommendation in response)
