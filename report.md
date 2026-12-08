# Advanced Cloud Computing Coursework


>Student Number: 14121029
>
>Name: Meilen Vorkel
>
>Full submitted commit SHA: 
>
>**Github Repository Link:** https://github.com/the-coder-alchemist/CC-coursework


**Piazza API** is a RESTful discussion platform backend where authenticated users publish time-limited posts by topic (**Politics**, **Health**, **Sport**, **Tech**), react (`like`/`dislike`), and comment. Expired posts remain readable while rejecting new interactions. 


---


## **1. Architecture and Critical Reflection**

 
### How the components fit together
 
- `main.py` calls create_app() in `application.py`, which creates the database tables, mounts the auth, profile and posts routers and exposes a /health endpoint.
- Routers handle HTTP, Pydantic schemas in `schemas.py` validate input and shape output and SQLAlchemy models in `models.py` map to the SQLite tables.
- database.py provides the engine and a `get_db` dependency that opens a session per request and closes it afterwards.
- `security.py` manages Argon2 password hashing and JWT creation.
- The engine is passed into `create_app()` and `get_db` can be overridden, so the same code runs against a temporary database in tests and a persistent database in production.


### Technology choices

- `FastAPI` handles automatic validation, dependency injection and interactive documentation suited to a small REST API with several protected routes.
- `SQLAlchemy` gives a clear model layer with relationships. `SQLite` needs no separate database server, which kept setup and testing simple.
- `pwdlib` hashes passwords with `Argon2`, and 30-minute HS256 tokens. The app refuses to start if `JWT_SECRET` is under 32 characters, so a weak key can't be deployed by accident.
- `Docker` and `Kubernetes` handles the image build. The `ConfigMap` holds settings, a secret holds `JWT_SECRET`, and a `PersistentVolumeClaim` keeps the database across restarts.
- `pytest` allows each test to gets a fresh temporary database, multiple test walks through the full user scenario, and datetime to test post expiry without waiting.


### Trade-offs

- post status is calculated at read time, which avoids background jobs but adds work to every read.
- comma-separated topics are simple, but they will not query efficiently.
- string timestamps are awkward to compare, and expires_at is checked by hand in the route rather than in the schema, so validation is split across layers.
- SQLite on a ReadWriteOnce volume forces one replica with the `Recreate` strategy. Each deploy causes brief downtime and the service cannot scale horizontally.
- the `PVC` protects data from pod loss but is a single copy, so a lost volume means lost data.


### What I learned from implementation and testing
 
- Passing the engine into `create_app()` and overriding `get_db` made testing straightforward, because each test could use its own temporary database.
- Testing showed that validation was split between schemas and route handlers, which could be easier to maintain in one place.


### Weaknesses identified

- the service exposes plain HTTP, so passwords and tokens travel unencrypted.


### Improvements

- add refresh tokens so the short access token doesn't force frequent re-login.


### **Piazza Diagram**

(../appendix/assets/piazzadiagram.png)



## **2.Implementation**


### Data model

- Four `SQLAlchemy models` map to SQLite tables: User, Post, Comment and Reaction.
- Post stores the author's email, title, body, a comma-separated topics string, ISO-format created_at and expires_at strings, and likes and dislikes counters.
- Comment and Reaction each have a foreign key to Post.
- User has a unique, indexed email and stores only the `Argon2` hashed_password, never the plain password.
- Tables are created at startup by Base.metadata.create_all, using the engine passed into `create_app()`.


### Authentication

- POST /auth/register checks for an existing email and returns 409 if found. It also catches IntegrityError on commit, so two simultaneous registrations still produce 409 rather than a server error.
- POST /auth/login verifies the password against the stored hash and returns the same 401 message whether the email or the password is wrong, so it doesn't reveal which accounts exist.
- On success, create_access_token signs an HS256 JWT with the email as the subject and a 30-minute expiration time.
- get_current_user reads the Bearer header, decodes the token with expiration time and subject required then loads the user. A missing, expired, wrongly signed or unknown-user token all return 401.
- the app refuses to start if the JWT_SECRET is shorter than 32 characters.

### Validation

- Pydantic schemas handle the first layer: EmailStr for emails, 3 to 50 characters for usernames, at least 6 for passwords, and non-empty post and comment text.
- Route handlers add stricter checks: Whitespace-only titles, bodies and comments are rejected with 422.
- Topics must be a non-empty subset of Politics, Health, Sport and Tech.
- expires_at must include an explicit timezone and be later than the creation time.
- Reaction values must be like or dislike, and query filters for topic and status are also checked.
- Inputs are trimmed before being stored.

### Piazza rules

- Authentication required: creating posts, reacting and commenting need a valid token.
- Expiry: status is "Live" or "Expired" that are calculated at read time. Reactions and comments on an expired post return 409, but the post and its comments stay readable.
- No self-reactions: an author who reacts to their own post gets 403.
- One reaction per user: each user has a single reaction per post. Repeating the same value changes nothing, and switching moves one count from like to dislike, or the reverse.
- Browsing: GET /posts can filter by topic and status, and a post can belong to more than one topic.
- Most active: GET /topics/{topic}/most-active returns the live post in that topic with the highest likes plus dislikes. Ties go to the newer post.


## **3.Automated Testing**
  
### Approach and isolation

- Tests use pytest with FastAPI TestClient, so they exercise the real routes, validation and database logic through HTTP rather than calling functions directly.
- conftest.py sets a test-only JWT_SECRET before the app is imported and no real secret is needed.
- fresh SQLite database is created in a temporary directory for every test, passes it to create_app() and overrides get_db with dependency_overrides. Tests cannot affect each other or the production database and the engine is disposed of afterwards.

### Summary of tests

**test_auth.py (unit and API):**
- Checks that password hashing produces a different value from the plain text and that verification accepts the right password and rejects a wrong one.
- Covers registration (201, response contains only id, username and email), duplicate registration (409), login, and access to /profile/me with the issued token.

**test_piazza.py (API):**
- test_tc01_to_tc20_piazza_end_to_end follows a scenario with four users: registration, login, unauthenticated rejection, post creation, browsing, reactions, comments, a Health post, expiry and most-active ranking.
- test_edge_cases_and_validation covers error responses.
- test_reaction_switching_and_repeating checks that counts stay correct.

### Representative cases

- Business rules: a self-reaction returns 403, and a reaction on an expired post returns 409.
- Validation: blank titles, unknown topics, expiry without a timezone, expiry in the past and invalid reaction values all return 422.
- Reactions: repeating a like leaves counts unchanged, and switching to dislike moves the count across.

### Results

tests/test_auth.py::test_hash_password PASSED                                                                                       [  9%]
tests/test_auth.py::test_registration_login_and_profile PASSED                                                                      [ 18%]
tests/test_auth.py::test_bad_login[body0] PASSED                                                                                    [ 27%]
tests/test_auth.py::test_bad_login[body1] PASSED                                                                                    [ 36%]
tests/test_auth.py::test_invalid_registration PASSED                                                                                [ 45%]
tests/test_auth.py::test_reject_token[missing] PASSED                                                                               [ 54%]
tests/test_auth.py::test_reject_token[invalid] PASSED                                                                               [ 63%]
tests/test_auth.py::test_reject_token[expired] PASSED                                                                               [ 72%]
tests/test_auth.py::test_reject_token[no-expiry] PASSED                                                                             [ 81%]
tests/test_auth.py::test_reject_token[unknown-user] PASSED                                                                          [ 90%]
tests/test_auth.py::test_reject_token[bad-signature] PASSED  

tests/test_piazza.py::test_tc01_to_tc20_piazza_end_to_end PASSED                                                                    [ 33%]
tests/test_piazza.py::test_edge_cases_and_validation PASSED                                                                         [ 66%]
tests/test_piazza.py::test_reaction_switching_and_repeating PASSED                                                                  [100%]

### Limitations

- The tests run against SQLite only therefore the behaviour might be different for other database or concurrent load.
- Race conditions are not tested. For example, nothing checks simultaneous reactions as Reaction has no unique constraint.
- Expiry is tested by patching datetime, which depends on the import style in routers/posts.py.
- There are no tests for the Docker image or Kubernetes and no performance or security testing beyond the token checks.


## **4.Containerisation**

## Image design

- requirements.txt is copied and installed before the source code.
- only the application files and routers/ are copied in, so tests and conftest.py stay out of the image.
- /data is created for the SQLite file and the Kubernetes PersistentVolumeClaim mounts over it.
- The container exposes port 8000 and starts uvicorn main:app on 0.0.0.0, so it is reachable from outside the container.
- DATABASE_URL comes from a ConfigMap.

## Registry reference

- image is published to Docker Hub as meistudent/piazza-api:4.
- deployment pins this version tag so each deployment is reproducible.

## VM execution

- once the vm is created, github repository is cloned to get the application file using the google cloud terminal.
- the image was first built for piazza-api:3 and then ran and tested using curl or running a browser using the external IP address. 


**Docker image console evidence**

(../appendix/assets/milestone4.15.png)

**Docker tag image evidence**

(../appendix/assets/Docker.png)


## **5.Kubernetes Deployment**

### Deployment

- deployment.yaml defines a Deployment named piazza-api with one replica, running the image meistudent/piazza-api:4 on container port 8000.
- ConfigMap loads DATABASE_URL from the piazza-config.
- service.yaml creates a LoadBalancer Service named piazza-api-lb. 
- Applying the application with kubectl apply -f and checking kubectl get pods,svc confirms that the pod is running.

### Storage

- pvc.yaml requests a 1Gi ReadWriteOnce PersistentVolumeClaim named piazza-sqlite-pvc.
- deployment mounts it at /data, and the ConfigMap points to DATABASE_URL at sqlite:////data/piazza.db, so the database file lives on the volume.
- data survives container crashes, pod restarts and redeployments.
- ReadWriteOnce and SQLite limits the app to one writer.

### Pod replacement

- deployment uses the Recreate strategy, so Kubernetes stops the old pod before it starts the new one.
This prevents two pods from opening the same SQLite file at once.
- by deleting the running pod with kubectl delete pod, the deployment's ReplicaSet creates a replacement, the PVC is reattached, and data remains persistent.


### Update

- to release a new version, build and push the image with a new tag, then change the image line in deployment.yaml (for example from :4 to :5) and run kubectl apply -f deployment.yaml.
- kubectl rollout status deployment/piazza-api shows progress. 


### Cleanup

- kubectl delete -f service removes the service.
- delete the kubernetes cluster in the google cloud console




