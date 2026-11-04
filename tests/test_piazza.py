from datetime import datetime, timedelta, timezone
from unittest.mock import patch
import pytest


OLGA = {"username": "Olga", "email": "olga@example.com", "password": "password123"}
NICK = {"username": "Nick", "email": "nick@example.com", "password": "password123"}
MARY = {"username": "Mary", "email": "mary@example.com", "password": "password123"}
NESTOR = {"username": "Nestor", "email": "nestor@example.com", "password": "password123"}


def get_token(client, user_data):
    # Helper to register and login a user, returning their bearer token.
    client.post("/auth/register", json=user_data)
    response = client.post("/auth/login", json={"email": user_data["email"], "password": user_data["password"]})
    return response.json()["access_token"]


def test_tc01_to_tc20_piazza_end_to_end(client):
    # TC01: Olga, Nick, Mary and Nestor register successfully
    for user in [OLGA, NICK, MARY, NESTOR]:
        res = client.post("/auth/register", json=user)
        assert res.status_code == 201

    # TC02: All four users log in and receive tokens
    olga_token = get_token(client, OLGA)
    nick_token = get_token(client, NICK)
    mary_token = get_token(client, MARY)
    nestor_token = get_token(client, NESTOR)

    # TC03: Olga’s request without a token is rejected
    future_expiry = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
    res_no_token = client.post("/posts", json={
        "title": "Tech Discussion",
        "body": "Cloud computing",
        "topics": ["Tech"],
        "expires_at": future_expiry
    })
    assert res_no_token.status_code == 401

    # TC04: Olga creates a Tech post with an expiry timestamp
    res_olga_post = client.post("/posts", headers={"Authorization": f"Bearer {olga_token}"}, json={
        "title": "Olga's Tech Post",
        "body": "Containers discussion",
        "topics": ["Tech"],
        "expires_at": future_expiry
    })
    assert res_olga_post.status_code == 201
    olga_post_id = res_olga_post.json()["id"]

    # TC05: Nick creates another Tech post
    res_nick_post = client.post("/posts", headers={"Authorization": f"Bearer {nick_token}"}, json={
        "title": "Nick's Tech Post",
        "body": "Microservices",
        "topics": ["Tech"],
        "expires_at": future_expiry
    })
    assert res_nick_post.status_code == 201
    nick_post_id = res_nick_post.json()["id"]

    # TC06: Mary creates another Tech post
    res_mary_post = client.post("/posts", headers={"Authorization": f"Bearer {mary_token}"}, json={
        "title": "Mary's Tech Post",
        "body": "Kubernetes scaling",
        "topics": ["Tech"],
        "expires_at": future_expiry
    })
    assert res_mary_post.status_code == 201
    mary_post_id = res_mary_post.json()["id"]

    # TC07: Tech browsing returns three posts with no initial reactions or comments
    browse_tech = client.get("/posts?topic=Tech&status=Live")
    assert browse_tech.status_code == 200
    posts = browse_tech.json()
    assert len(posts) == 3
    for p in posts:
        assert p["likes"] == 0
        assert p["dislikes"] == 0
        assert p["comments"] == []

    # TC08: Nick and Olga like Mary’s post
    client.put(f"/posts/{mary_post_id}/reaction", headers={"Authorization": f"Bearer {nick_token}"}, json={"value": "like"})
    client.put(f"/posts/{mary_post_id}/reaction", headers={"Authorization": f"Bearer {olga_token}"}, json={"value": "like"})

    # TC09: Nestor likes Nick’s post and dislikes Mary’s post
    client.put(f"/posts/{nick_post_id}/reaction", headers={"Authorization": f"Bearer {nestor_token}"}, json={"value": "like"})
    client.put(f"/posts/{mary_post_id}/reaction", headers={"Authorization": f"Bearer {nestor_token}"}, json={"value": "dislike"})

    # TC10: Counts show Mary with two likes and one dislike, and Nick with one like
    mary_check = client.get(f"/posts/{mary_post_id}").json()
    nick_check = client.get(f"/posts/{nick_post_id}").json()
    assert mary_check["likes"] == 2
    assert mary_check["dislikes"] == 1
    assert nick_check["likes"] == 1

    # TC11: Mary’s attempt to like her own post is rejected (403)
    mary_self_reaction = client.put(f"/posts/{mary_post_id}/reaction", headers={"Authorization": f"Bearer {mary_token}"}, json={"value": "like"})
    assert mary_self_reaction.status_code == 403

    # TC12: Nick and Olga each add at least two comments to Mary’s post
    client.post(f"/posts/{mary_post_id}/comments", headers={"Authorization": f"Bearer {nick_token}"}, json={"body": "Great post!"})
    client.post(f"/posts/{mary_post_id}/comments", headers={"Authorization": f"Bearer {nick_token}"}, json={"body": "Very informative."})
    client.post(f"/posts/{mary_post_id}/comments", headers={"Authorization": f"Bearer {olga_token}"}, json={"body": "Agreed!"})
    client.post(f"/posts/{mary_post_id}/comments", headers={"Authorization": f"Bearer {olga_token}"}, json={"body": "Thanks for sharing."})

    # TC13: Browsing returns the correct reaction counts and comments
    mary_detail = client.get(f"/posts/{mary_post_id}").json()
    assert len(mary_detail["comments"]) == 4

    # TC14: Nestor creates a Health post
    health_expiry = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
    res_health = client.post("/posts", headers={"Authorization": f"Bearer {nestor_token}"}, json={
        "title": "Health & Fitness",
        "body": "Daily exercise tips",
        "topics": ["Health"],
        "expires_at": health_expiry
    })
    assert res_health.status_code == 201
    health_post_id = res_health.json()["id"]

    # TC15: Health browsing returns the appropriate Health post
    browse_health = client.get("/posts?topic=Health")
    assert browse_health.status_code == 200
    assert len(browse_health.json()) == 1
    assert browse_health.json()[0]["id"] == health_post_id

    # TC16: Mary comments on Nestor’s live Health post
    res_comment = client.post(f"/posts/{health_post_id}/comments", headers={"Authorization": f"Bearer {mary_token}"}, json={"body": "Helpful tips!"})
    assert res_comment.status_code == 201

    # TC17 & TC18: Expiry testing for Health post using time mocking
    past_time = datetime.now(timezone.utc) + timedelta(hours=2)
    with patch("routers.posts.datetime") as mock_dt:
        mock_dt.now.return_value = past_time
        mock_dt.fromisoformat = datetime.fromisoformat

        # Attempting reaction after expiry should be rejected (409)
        expired_reaction = client.put(f"/posts/{health_post_id}/reaction", headers={"Authorization": f"Bearer {mary_token}"}, json={"value": "like"})
        assert expired_reaction.status_code == 409

        # Expired health post remains readable with its existing comment
        expired_get = client.get(f"/posts/{health_post_id}")
        assert expired_get.status_code == 200
        assert expired_get.json()["status"] == "Expired"
        assert len(expired_get.json()["comments"]) == 1

    # TC19: Expired-post browsing for Sport returns an empty list when none exist
    browse_sport_expired = client.get("/posts?topic=Sport&status=Expired")
    assert browse_sport_expired.status_code == 200
    assert browse_sport_expired.json() == []

    # TC20: Mary’s post is the most-active Tech post while relevant Tech posts remain live
    most_active = client.get("/topics/Tech/most-active")
    assert most_active.status_code == 200
    winner_list = most_active.json()
    assert len(winner_list) == 1
    assert winner_list[0]["id"] == mary_post_id


def test_edge_cases_and_validation(client):
    token = get_token(client, OLGA)
    future = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()

    # Duplicate registration
    assert client.post("/auth/register", json=OLGA).status_code == 409

    # Incorrect login
    assert client.post("/auth/login", json={"email": OLGA["email"], "password": "wrong"}).status_code == 401

    # Whitespace title/body validation (422)
    assert client.post("/posts", headers={"Authorization": f"Bearer {token}"}, json={
        "title": "   ", "body": "Body", "topics": ["Tech"], "expires_at": future
    }).status_code == 422

    # Invalid topic validation (422)
    assert client.post("/posts", headers={"Authorization": f"Bearer {token}"}, json={
        "title": "Title", "body": "Body", "topics": ["InvalidTopic"], "expires_at": future
    }).status_code == 422

    # Expiry without explicit timezone (422)
    assert client.post("/posts", headers={"Authorization": f"Bearer {token}"}, json={
        "title": "Title", "body": "Body", "topics": ["Tech"], "expires_at": "2027-06-01T12:00:00"
    }).status_code == 422

    # Expiry before creation time (422)
    past_expiry = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
    assert client.post("/posts", headers={"Authorization": f"Bearer {token}"}, json={
        "title": "Title", "body": "Body", "topics": ["Tech"], "expires_at": past_expiry
    }).status_code == 422

    # Non-existent resource (404)
    assert client.get("/posts/99999").status_code == 404
    assert client.put("/posts/99999/reaction", headers={"Authorization": f"Bearer {token}"}, json={"value": "like"}).status_code == 404
    assert client.post("/posts/99999/comments", headers={"Authorization": f"Bearer {token}"}, json={"body": "Hello"}).status_code == 404

    # Invalid reaction value (422)
    p_res = client.post("/posts", headers={"Authorization": f"Bearer {token}"}, json={
        "title": "Title", "body": "Body", "topics": ["Tech"], "expires_at": future
    }).json()
    other_token = get_token(client, NICK)
    assert client.put(f"/posts/{p_res['id']}/reaction", headers={"Authorization": f"Bearer {other_token}"}, json={"value": "love"}).status_code == 422


def test_reaction_switching_and_repeating(client):
    olga_token = get_token(client, OLGA)
    nick_token = get_token(client, NICK)
    future = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()

    p = client.post("/posts", headers={"Authorization": f"Bearer {olga_token}"}, json={
        "title": "Reaction Test", "body": "Testing reactions", "topics": ["Sport"], "expires_at": future
    }).json()
    post_id = p["id"]

    # Nick likes
    res1 = client.put(f"/posts/{post_id}/reaction", headers={"Authorization": f"Bearer {nick_token}"}, json={"value": "like"})
    assert res1.json()["likes"] == 1
    assert res1.json()["dislikes"] == 0

    # Repeating same reaction (like) does not change counts
    res2 = client.put(f"/posts/{post_id}/reaction", headers={"Authorization": f"Bearer {nick_token}"}, json={"value": "like"})
    assert res2.json()["likes"] == 1
    assert res2.json()["dislikes"] == 0

    # Switching from like to dislike replaces it
    res3 = client.put(f"/posts/{post_id}/reaction", headers={"Authorization": f"Bearer {nick_token}"}, json={"value": "dislike"})
    assert res3.json()["likes"] == 0
    assert res3.json()["dislikes"] == 1
    