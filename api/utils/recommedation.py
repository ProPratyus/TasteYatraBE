
from collections import defaultdict
import math

def jaccard_similarity(set1, set2):
    intersection = len(set1 & set2)
    union = len(set1 | set2)
    similarity = intersection / union if union else 0
    # print(f"Jaccard Similarity: {similarity:.4f}")
    return similarity

def cosine_similarity(vec1, vec2):
    dot_product = sum(vec1[key] * vec2.get(key, 0) for key in vec1)
    magnitude1 = math.sqrt(sum(val**2 for val in vec1.values()))
    magnitude2 = math.sqrt(sum(val**2 for val in vec2.values()))
    similarity = dot_product / (magnitude1 * magnitude2) if magnitude1 and magnitude2 else 0
    # print(f"Cosine Similarity: {similarity:.4f}")
    return similarity

def find_similar_users(target_user, all_users):
    similarities = []
    for user in all_users:
        # print("User:", target_user['name'] , "Other User:", user['name'])
        jaccard_sim = jaccard_similarity(target_user['favorites'], user['favorites'])
        cosine_sim = cosine_similarity(target_user['reviews'], user['reviews'])
        similarity_score = 0.5 * jaccard_sim + 0.5 * cosine_sim  # Weighted Combination
        # print("Simlar Score", similarity_score)
        similarities.append((user['id'], similarity_score))
    
    similarities.sort(key=lambda x: x[1], reverse=True)
    # print("Similar Users:", similarities)
    return similarities

def compute_restaurant_ratings(reviews):
    ratings = defaultdict(list)
    for review in reviews:
        ratings[review['restaurant_id']].append(review['rating'])
    
    avg_ratings = {key: sum(vals) / len(vals) for key, vals in ratings.items()}
    return avg_ratings


def content_based_filtering(target_restaurant, all_restaurants):
    similarities = []
    target_tags = set(target_restaurant.tags.all())

    for restaurant in all_restaurants:
        if restaurant.id == target_restaurant.id:
            continue
        other_tags =set(restaurant.tags.all())
        similarity = len(target_tags & other_tags) / len(target_tags | other_tags) if target_tags | other_tags else 0
        similarities.append((restaurant.id, similarity))

    return sorted(similarities, key=lambda x: x[1], reverse=True)
