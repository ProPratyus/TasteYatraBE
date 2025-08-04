import math
from collections import defaultdict
from django.test import TestCase
from api.models import CustomUser, Restaurant, Tag, Review

# === RECOMMENDATION FUNCTIONS ===
# Recommendation functions
def jaccard_similarity(set1, set2):
    """Calculates Jaccard similarity between two sets and prints the result."""
    intersection = len(set1 & set2)
    union = len(set1 | set2)
    similarity = intersection / union if union else 0
   
    return similarity

def cosine_similarity(vec1, vec2):
    """Calculates Cosine similarity between two rating vectors and prints the result."""
    dot_product = sum(vec1[key] * vec2.get(key, 0) for key in vec1)
    magnitude1 = math.sqrt(sum(val**2 for val in vec1.values()))
    magnitude2 = math.sqrt(sum(val**2 for val in vec2.values()))
    similarity = dot_product / (magnitude1 * magnitude2) if magnitude1 and magnitude2 else 0
 
    return similarity

def find_similar_users(target_user, all_users):
    """Finds the most similar users based on favorites and reviews, and prints results."""
    similarities = []
    for user in all_users:
        print("User:", target_user['name'],', ' "Other User:", user['name'])
        jaccard_sim = jaccard_similarity(target_user['favorites'], user['favorites'])
        cosine_sim = cosine_similarity(target_user['reviews'], user['reviews'])
        similarity_score = 0.5 * jaccard_sim + 0.5 * cosine_sim  # Weighted Combination
        similarities.append((user['id'], similarity_score))
    
    similarities.sort(key=lambda x: x[1], reverse=True)
  
    return similarities

def compute_restaurant_ratings(reviews):
    """Computes average restaurant ratings and prints results."""
    ratings = defaultdict(list)
    for review in reviews:
        ratings[review['restaurant_id']].append(review['rating'])
    
    avg_ratings = {key: sum(vals) / len(vals) for key, vals in ratings.items()}

    return avg_ratings


def content_based_filtering(target_restaurant, all_restaurants):
    """Finds similar restaurants based on shared tags."""
    similarities = []
    target_tags = set(target_restaurant.tags.all())

    for restaurant in all_restaurants:
        if restaurant.id == target_restaurant.id:
            continue
        other_tags = set(restaurant.tags.all())
        similarity = len(target_tags & other_tags) / len(target_tags | other_tags) if target_tags | other_tags else 0
        similarities.append((restaurant.id, similarity))

   
    return sorted(similarities, key=lambda x: x[1], reverse=True)


class RecommendationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        """Runs once before all test methods."""
        CustomUser.objects.all().delete()  # Clean previous test data

        # Create 5 test users
        cls.users = [
            CustomUser.objects.create_user(username=name, email=f"{name.lower()}@test.com", password="securepassword", google_id=f"google_{name.lower()}")
            for name in ["Pratyus", "Pranaya", "Sabib", "Ram", "Shyam"]
        ]

        # Create test tags
        cls.tag1 = Tag.objects.create(name="Italian")
        cls.tag2 = Tag.objects.create(name="Fast Food")
        cls.tag3 = Tag.objects.create(name="Chinese")
        cls.tag4 = Tag.objects.create(name="Dessert")
        cls.tag5 = Tag.objects.create(name="Coffee")

        # Create 5 restaurants
        cls.restaurants = [
            Restaurant.objects.create(name="Pasta House", location="Kathmandu", price="$$", opening_hours="10 AM - 10 PM", description="Best pasta in town"),
            Restaurant.objects.create(name="Burger Point", location="Lalitpur", price="$$", opening_hours="11 AM - 11 PM", description="Juicy burgers!"),
            Restaurant.objects.create(name="Noodle King", location="Bhaktapur", price="$$", opening_hours="9 AM - 9 PM", description="Authentic Chinese noodles"),
            Restaurant.objects.create(name="Sweet Delights", location="Kathmandu", price="$", opening_hours="10 AM - 8 PM", description="Delicious desserts"),
            Restaurant.objects.create(name="Cafe Bliss", location="Lalitpur", price="$$", opening_hours="7 AM - 11 PM", description="Cozy cafe with great coffee"),
        ]

        # Assign additional tags to restaurants for better similarity testing
        cls.restaurants[0].tags.add(cls.tag1, cls.tag2)  # Pasta House -> Italian, Fast Food
        cls.restaurants[1].tags.add(cls.tag2)  # Burger Point -> Fast Food
        cls.restaurants[2].tags.add(cls.tag3, cls.tag2)  # Noodle King -> Chinese, Fast Food
        cls.restaurants[3].tags.add(cls.tag4, cls.tag5)  # Sweet Delights -> Dessert, Coffee
        cls.restaurants[4].tags.add(cls.tag5)  # Cafe Bliss -> Coffee

        # Assign favorite restaurants to users with more overlap
        cls.users[0].favorite_restaurants.add(cls.restaurants[2])  # Pratyus -> Noodle King
        cls.users[1].favorite_restaurants.add(cls.restaurants[0])  # Pranaya -> Pasta House
        cls.users[2].favorite_restaurants.add(cls.restaurants[1])  # Sabib -> Burger Point
        cls.users[3].favorite_restaurants.add(cls.restaurants[2])  # Ram -> Noodle King
        cls.users[4].favorite_restaurants.add(cls.restaurants[3])  # Shyam -> Sweet Delights

        # Create reviews
        cls.reviews = [
            Review.objects.create(user=cls.users[0], restaurant=cls.restaurants[0], rating=5, review_text="Amazing food!"),
            Review.objects.create(user=cls.users[0], restaurant=cls.restaurants[1], rating=4, review_text="Great burgers!"),
            Review.objects.create(user=cls.users[1], restaurant=cls.restaurants[1], rating=5, review_text="Loved it!"),
            Review.objects.create(user=cls.users[1], restaurant=cls.restaurants[2], rating=3, review_text="Average taste."),
            Review.objects.create(user=cls.users[2], restaurant=cls.restaurants[2], rating=4, review_text="Good noodles."),
            Review.objects.create(user=cls.users[2], restaurant=cls.restaurants[3], rating=5, review_text="Best desserts ever!"),
            Review.objects.create(user=cls.users[3], restaurant=cls.restaurants[3], rating=4, review_text="Loved the sweets."),
            Review.objects.create(user=cls.users[3], restaurant=cls.restaurants[4], rating=3, review_text="Nice coffee."),
            Review.objects.create(user=cls.users[4], restaurant=cls.restaurants[4], rating=5, review_text="Best cafe!"),
        ]

    def test_user_similarity(self):
        """Test user similarity based on favorites and reviews."""
        all_users = [
            {"id": user.id, "name": user.username, "favorites": set(user.favorite_restaurants.values_list('id', flat=True)), "reviews": {review.restaurant.id: review.rating for review in user.reviews.all()}}
            for user in CustomUser.objects.all()
        ]
        target_user = all_users[0]  # Pratyus

        print(f"Target User: {target_user['name']}")  # Print target user's name
        similar_users = find_similar_users(target_user, all_users)

        print("Similar Users:")
        for user_id, similarity_score in similar_users:
            print(f"User ID: {user_id}, Similarity Score: {similarity_score}")  # Print similar users

        self.assertGreaterEqual(len(similar_users), 1)

    def test_restaurant_similarity(self):
        """Test restaurant similarity based on shared tags."""
        target_restaurant = self.restaurants[0]  # Pasta House
        print(f"Target Restaurant: {target_restaurant.name}")  # Print target restaurant's name
        similar_restaurants = content_based_filtering(target_restaurant, self.restaurants)

        print("Similar Restaurants:")
        for restaurant_id, similarity_score in similar_restaurants:
            print(f"Restaurant ID: {restaurant_id}, Similarity Score: {similarity_score}")  # Print similar restaurants

        self.assertGreaterEqual(len(similar_restaurants), 1)

    def test_compute_ratings(self):
        """Test average rating computation for restaurants."""
        reviews = [{"restaurant_id": review.restaurant.id, "rating": review.rating} for review in Review.objects.all()]
        ratings = compute_restaurant_ratings(reviews)

        print("Computed Restaurant Ratings:")
        for restaurant_id, avg_rating in ratings.items():
            print(f"Restaurant ID: {restaurant_id}, Average Rating: {avg_rating}")  # Print restaurant ratings

        self.assertEqual(len(ratings), 5)
