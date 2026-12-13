# Development Log


### Commit: 9450d0c

Date commited: Oct 22, 2026

Commit Message: **Initial Folder Structure Commit**

Link: [Initial Folder Structure Commit](https://github.com/the-coder-alchemist/CC-coursework/commit/9450d0c6b76942d972b42a144aa7b26861b79baa/)


Initial commit that created the initial folder structure for the project and the repository including requirements.txt, markdown files and folders.


### Commit: f52b4d5

Date commited: Oct 27, 2026

Commit Message: **First milestone for data model, schema, fastapi database connection**

Link: [First milestone](https://github.com/the-coder-alchemist/CC-coursework/commit/f52b4d56a695df553cb7831a99a0ae724fce0623/)

Elapsed Period: 5 days

Second commit that created the application.py, database.py, main.py, models.py and schema.py. Included are the creation of the data model, schema of the database and the fastapi connection with get and post protocol for the initial post. Validation for the initial post were also created such as no unneccesary white spaces for the title or body are allowed, expiry date can't be less than the current date or topic should be in the allowed list of topics.


### Commit: 9de9327

Date commited: Nov 4, 2026

Commit Message: **3rd milestone for application testing and login/auth functionality**

Link: [3rd milestone](https://github.com/the-coder-alchemist/CC-coursework/commit/9de9327d78fc96b99ea114114d599c2c4d31f6ae/)

Elapsed Period: 9 days

Third commit that created the conftest.py, test_auth.py, test_piazza.py, security.py, posts.py, profile.py and auth.py. pytest file allowed for the validation to be tested on a temporary database for the different required scenario for testing. Integerated the router file in the application and the user log in validation in the model and schema application.


### Commit: 3b7af8d

Date commited: Nov 23, 2026

Commit Message: **Milestone 4 Docker**

Link: [Milestone 4 Docker](https://github.com/the-coder-alchemist/CC-coursework/commit/3b7af8de2ded19f6bb2753398a2e57d21d259d98/)

Elapsed Period: 19 days

The image was built, ran on GCP VM and verified the API through the VM’s address. Published the image to Docker Hub using an explicit version tag. Recorded the version tags and image digests. Used the configuration to select the database location and JWT secret. The SQLite database was stored outside the container’s disposable filesystem for data persistence.


### Commit: accd99d

Date commited: Nov 28, 2026

Commit Message: **Milestone 5 Kubernetes**

Link: [Milestone 5](https://github.com/the-coder-alchemist/CC-coursework/commit/accd99d9016dbc9eb26007e9a2fe22264564c341/)

Elapsed Period: 5 days

Created the required yaml file for the deployment and storage of the application in a kubernetes pod. Tested the Recreate functionality that preserves the persistent data and a clean up was done at the end.


### Commit: 9e27575

Date commited: December 8, 2026

Commit Message: **Documentation**

Link: [Documentation](https://github.com/the-coder-alchemist/CC-coursework/commit/9e2757556b25821ebb6d3ffbf5dcf6942d9a4f72/)

Created the README, Development Log and Appendix. 


### Commit: afc344e

Date commited: December 13, 2026

Commit Message: **Final Commit**

Link: [Final Commit](https://github.com/the-coder-alchemist/CC-coursework/commit/afc344ed7545e728c7f77863aa880dbb5e110f36)

Final Commit for clean up of documentation and appendix. 


| Date             | Commit      | Commit Message                   | URL Link                 | Elapsed Day |
| ---------------- | ----------- | ---------------------------------|------------------------- |------------|
| Oct 22, 2026     | 9450d0c     | Initial Folder Structure Commit | [Initial Folder Structure Commit](https://github.com/the-coder-alchemist/CC-coursework/commit/9450d0c6b76942d972b42a144aa7b26861b79baa/) |           |
| Oct 27, 2026     | f52b4d5     | First milestone for data model, schema, fastapi databse connection |  [First milestone](https://github.com/the-coder-alchemist/CC-coursework/commit/f52b4d56a695df553cb7831a99a0ae724fce0623/) |  5 days  |
| Nov 4, 2026      | 9de9327     | 3rd milestone for application testing and login/auth functionality | [3rd milestone](https://github.com/the-coder-alchemist/CC-coursework/commit/9de9327d78fc96b99ea114114d599c2c4d31f6ae/) |  9 days  |
| Nov 23, 2026     | 3b7af8d     | Milestone 4 Docker              | [Milestone 4 Docker](https://github.com/the-coder-alchemist/CC-coursework/commit/3b7af8de2ded19f6bb2753398a2e57d21d259d98/) | 19 days  |
| Nov 28, 2026     | accd99d     | Milestone 5 Kubernetes          | [Milestone 5](https://github.com/the-coder-alchemist/CC-coursework/commit/accd99d9016dbc9eb26007e9a2fe22264564c341/) | 6 days  |
| Dec 8, 2026      |  9e27575    | Documentation                   | [Documentation](https://github.com/the-coder-alchemist/CC-coursework/commit/9e2757556b25821ebb6d3ffbf5dcf6942d9a4f72) | 10 days |
| Dec 13, 2026     |  afc344e    | Final Commit                    | [Final Commit](https://github.com/the-coder-alchemist/CC-coursework/commit/afc344ed7545e728c7f77863aa880dbb5e110f36) | 5 days |