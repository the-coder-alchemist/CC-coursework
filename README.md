# Advanced Cloud Computing Coursework


>Student Number: 14121029
>
>Name: Meilen Vorkel
>
>Full submitted commit SHA: 
>
>**Github Repository Link:** [Piazza API](https://github.com/the-coder-alchemist/CC-coursework/)  



**Piazza API** is a RESTful discussion platform backend where authenticated users publish time-limited posts by topic (**Politics**, **Health**, **Sport**, **Tech**), react (`like`/`dislike`), and comment. Expired posts remain readable while rejecting new interactions. 


## README Content Navigation


[Main Technologies used](#main-technologies-used)  
[Prerequisites](#prerequisites)  
[Install dependencies](#installing-dependencies)  
[The command to run all tests with pytest](#the-command-to-run-all-tests-with-pytest)  
[Required configuration variables and SQLite database location](#required-configuration-variables-and-sqlite-database-location)  
[Commands to run the application locally and access its API documentation](#commands-to-run-the-application-locally-and-access-its-API-documentation)  
[Docker build run instructions and the versioned Docker Hub image reference](#docker-build-run-instructions-and-the-versioned-docker-hub-image-reference)  
[Kubernetes Deployment and Cleanup Instruction](#kubernetes-deployment-and-cleanup-instruction)  

---


### Folder structure

```text
CC-coursework/
├── appendix/
│   └── assets/
│   │   ├── Docker.png
│   │   ├── Milestone4.9.png
│   │   └── Milestone5.1.png
├── assignment/
│   ├── 02-application-requirements.md
│   ├── 03-testing-and-deployment.md
│   ├── 04-report-marking-and-submission.md
│   └── README.md
├── k8s/
│   ├── configmap.yaml
│   ├── deployment.yaml
│   ├── pvc.yaml
│   └── service.yaml
├── routers/
│   ├── __init__.py
│   ├── auth.py
│   ├── posts.py
│   └── profile.py
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   └── test_piazza.py
├── .dockerignore
├── .env.example
├── .gitignore
├── application.py
├── database.py
├── Dockerfile
├── Development-Log.md
├── LICENSE
├── main.py
├── models.py
├── README.md
├── report.md
├── requirements.txt
├── schemas.py
└── security.py
```

### Main Technologies used

* **Framework & Validation:** Python 3.14, FastAPI, Pydantic 
* **Data Persistence:** SQLAlchemy, SQLite
* **Authentication:** JWT Bearer tokens
* **Testing:** (pytest/TestClient)
* **Containerisation & Orchestration:** Docker, Docker Hub, Google Kubernetes Engine (GKE)


### Prerequisites

* Python
* Docker (for container builds)
* Kubernetes (for Load Balancer)
* kubectl and gcloud CLI (for GKE deployment)


### Installing dependencies

1. Clone the Github repository.

On your computer, open a new, **fresh VS Code** window and a terminal and navigate to a folder.

Then run:

```bash
git clone https://github.com/the-coder-alchemist/CC-coursework.git
cd CC-coursework
```

2. Create and activate a virtual environment.

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

> Optional temporary PowerShell bypass (current session only): `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` Then run: `.\.venv\Scripts\Activate.ps1`


3. Install the dependencies in the `requirements.txt`.

```bash
python -m pip install -r requirements.txt
```

4. Check the installed packages.

```bash
python -m pip list
```


### The command to run all tests with pytest

5. From the project root, run the whole suite to test the validation rules.

```bash
python -m pytest -q
```


6. To run a specific test for the authorisation and view the label of the test. 

```bash
python -m pytest tests/test_auth.py -v
```

7. To run a specific test for the posts validation and view the label of the test. 

```bash
python -m pytest tests/test_piazza.py -v
```


### Required configuration variables and SQLite database location

8. Before starting the app, generate a secret.

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

9. Copy the result into an environment variable in the terminal where you run Uvicorn.

macOS/Linux:

```bash
export JWT_SECRET="paste-your-generated-value-here"
```

Windows PowerShell:

```powershell
$env:JWT_SECRET = "paste-your-generated-value-here"
```

Keep the value private and reuse it after restarting the terminal. Changing it invalidates existing tokens. A missing variable causes `KeyError: JWT_SECRET`; set it before starting the app.

This follows FastAPI's [password hashing and JWT guidance](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/), using JSON login and HTTP bearer authentication. No separate authorisation server is needed.


SQLite Database Location

* **Local execution:** Defaults to `sqlite:///./piazza.db` on local machine.
* **Docker & GKE execution:** Uses `sqlite:////data/piazza.db` on the VM and a `PersistentVolumeClaim` mounted at `/data` in GKE so data persists across container restarts and pod replacements.


### Commands to run the application locally and access its API documentation.

10. Run the app from the VS Code terminal.

```bash
uvicorn main:app --reload
```
 
11. Open your browser and visit.

```bash
http://127.0.0.1:8000/docs
```

12. Test `POST /auth/register`.

Use:

```json
{
  "username": "user01",
  "email": "user01@example.com",
  "password": "secret123"
}
```

Registration should return `201`; repeating it should return `409`.  

13. Test `POST /auth/login` with the same email and password. Incorrect credentials should return `401`.

You should receive:

```json
{
  "access_token": "...",
  "token_type": "bearer"
}
```

14. Copy the `access_token` value.

15. Click the **Authorize** button at the top of the docs page.

16. Paste only the token value, without quotes or the word `Bearer`.

17. Click **Authorize**.

18. Test `GET /profile/me`.
You should see the logged-in user's profile.

19. Key endpoints for request fields and response fields examples are available through FastAPI. To stop local server running through uvicorn, click Control C. 


### Docker build run instructions and the versioned Docker Hub image reference

Create a project and a virtual machine in the google cloud environment. Take note of the project id as this may differ from the project name. Start the VM and connect using SSH. Authorize the terminal to open.

20. Check the selected project.

```bash
gcloud config get-value project
```

21. Replace YOUR_PROJECT_ID below with your actual project ID. Run this command in Cloud Shell.

```bash
gcloud compute ssh vm-name --zone=us-central1-a --project=YOUR_PROJECT_ID
```

22. First connection only — create the lab user.

```bash
sudo adduser student
```

23. Grant administrator access.

```bash
sudo usermod -aG sudo student
```

24. Switch to the lab user and verify.

```bash
su - student
```

25. Clone the repository.

```bash
git clone https://github.com/the-coder-alchemist/CC-coursework.git piazza-app
cd piazza-app
```

26. Install and start Docker.

```bash
sudo apt update
sudo apt install docker.io
sudo systemctl enable --now docker
sudo systemctl is-active docker
docker --version
docker ps
```

27. Give your lab user access.

```bash
sudo usermod -aG docker "$USER"
```

28. Build the docker image.

```bash
docker build -t piazza-api:3 .
```


29. Test storage without volume.

```bash
docker run -d --name piazza-api -p 80:8000 --env-file .env piazza-api:3
dockers ps -a
docker logs piazza-api
curl --retry 10 --retry-all-errors --retry-delay 1 -i http://127.0.0.1/health
docker inspect piazza-api --format '{{json .Mounts}}
```

30. Create volume storage and create post in the browser using the external IP address while uvicorn is running.

```bash
docker stop piazza-api
docker rm piazza-api
docker volume create piazza-data
docker run -d --name piazza-api -p 80:8000 --env-file .env \
  --mount type=volume,source=piazza-data,target=/data \
  piazza-api:3
docker logs piazza-api  
```

31. Check the created record in the terminal.

```bash
curl --retry 10 --retry-all-errors --retry-delay 1 -i http://127.0.0.1/posts
```

32. Test for persistence of Data by removing piazza-api aplication and restarting.

```bash
docker stop piazza-api
docker rm piazza-api
docker run -d --name piazza-api -p 80:8000 --env-file .env \
  --mount type=volume,source=piazza-data,target=/data \
  piazza-api:3
docker logs piazza-api    
curl --retry 10 --retry-all-errors --retry-delay 1 -i http://127.0.0.1/posts
```

33. Inspect the volume data mount.

```bash
docker inspect piazza-api --format '{{json .Mounts}}
docker volume inspect piazza-data
```

34. Give your lab user access.

```bash
sudo usermod -aG docker "$USER"
```

35. Create an account and a public repository in Docker Hub then return in the terminal. Sign in from the VM using a token.

```bash
DOCKERHUB_USERNAME=your-docker-id
PUBLISHED_IMAGE="${DOCKERHUB_USERNAME}/piazza-api:3"
docker login --username "$DOCKERHUB_USERNAME"
```

36.Tag and push the existing image.

```bash
docker image inspect piazza-api:3 --format '{{.Id}}'
docker tag piazza-api:1 "$PUBLISHED_IMAGE"
docker image inspect "$PUBLISHED_IMAGE" --format '{{.Id}}'
docker push "$PUBLISHED_IMAGE"
docker ps -a
curl --retry 10 --retry-all-errors --retry-delay 1 -i http://127.0.0.1/health
curl --retry 10 --retry-all-errors --retry-delay 1 -i http://127.0.0.1/posts
docker volume inspect piazza-data
```

37.Pull the existing image.

```bash
docker pull "$PUBLISHED_IMAGE"
docker image inspect "$PUBLISHED_IMAGE" \
  --format '{{range .RepoDigests}}{{println .}}{{end}}'
```

**Docker Image Reference Evidence**

![Docker Evidence](../appendix/assets/milestone4.15.PNG)

![Docker Image Evidence](../appendix/assets/Docker.PNG)


### Kubernetes Deployment and Cleanup Instruction

Create a Kubernetes cluster in the Google Cloud Console. On the cluster's row, open **⋮ → Connect** and click **Run in Cloud Shell**. If the terminal does not open, copy the generated command, click **Activate Cloud Shell** in the top toolbar and paste it there. Press **Enter** to run it. If Cloud Shell asks you to authorise access, click **Authorize**. The command retrieves connection details for your project, zone and cluster and stores them in the configuration used by `kubectl`.


38. Connect to Kubernetes cluster.

```bash
gcloud container clusters get-credentials piazza-gke-mei33 --zone=europe-west1-b
kubectl get nodes
```

39. Clone the repository and move to the relevant directory.

```bash
git clone https://github.com/the-coder-alchemist/CC-coursework.git piazza-app
cd piazza-app
```

40. Create a Kubernetes secret for JWT authentication.
```bash
kubectl create secret generic piazza-secrets --from-literal=JWT_SECRET="$(openssl rand -hex 32)"
```

41. Create the storage and configuration map.

```bash
kubectl apply -f k8s/pvc.yaml -f k8s/configmap.yaml
```

42. Check the deployment.

```bash
kubectl get pvc piazza-sqlite-pvc
```
43. Deploy the application. 

```bash
kubectl apply -f k8s/deployment.yaml -f k8s/service.yaml
```

44. Check that deployment is succesful.

```bash
kubectl rollout status deployment/piazza-api
kubectl get pods -l app=piazza-api
```

45. Delete the Pod to check if another one gets automatically created.

```bash
kubectl delete pod -l app=piazza-api
```

46. Check the service.

```bash
kubectl get service piazza-api-lb
```

47. Store the external id in a variable.

```bash
EXTERNAL_IP=$(kubectl get service piazza-api-lb -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
```

48. Send an HTTP request.

```bash
curl -i "http://${EXTERNAL_IP}/"
```

49. Check the endpoints.

```bash
curl -i "http://${EXTERNAL_IP}/posts"
```

50. After updating the deployment.yaml image: meistudent/piazza-api:4 build a new Docker image.

```bash
docker build -t meistudent/piazza-api:4 .
```

51. Push the new image in Docker Hub.

```bash
docker push meistudent/piazza-api:4
kubectl apply -f k8s/deployment.yaml
```

52. Deleting the pod.

```bash
kubectl delete service piazza-api-lb --wait=true --timeout=10m
kubectl get services
exit
```

Confirm the Console project picker shows the correct course project. Open **Kubernetes Engine → Clusters**, find your correct cluster by its exact name, use **⋮ → Delete** and confirm. Wait for the cluster to disappear from the list. Deleting the cluster also removes its worker node and the Deployment and Service inside it.


Testing required


| Method | Endpoint                      | Purpose                                             | Successful response                       |
| ------ | ----------------------------- | --------------------------------------------------- | ----------------------------------------- |
| POST   | `/auth/register`              | Register a user                                     | `201`, public user details                |
| POST   | `/auth/login`                 | Authenticate a user                                 | `200`, access token and token type        |
| POST   | `/posts`                      | Create a post                                       | `201`, created post                       |
| GET    | `/posts`                      | Browse posts; optional `topic` and `status` filters | `200`, list of posts                      |
| GET    | `/posts/{post_id}`            | Retrieve one post                                   | `200`, post details                       |
| PUT    | `/posts/{post_id}/reaction`   | Set or replace the current user’s reaction          | `200`, updated reaction counts            |
| POST   | `/posts/{post_id}/comments`   | Add a comment                                       | `201`, created comment                    |
| GET    | `/topics/{topic}/most-active` | Retrieve the most-active live post                  | `200`, a list containing zero or one post |
| GET    | `/health`                     | Check application health                            | `200`, health status                      |



