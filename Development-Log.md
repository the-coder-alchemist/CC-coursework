## Dated Progress
Initial Commit to created the initial folder structure for the project and the repository.
commit: 9450d0c
link: https://github.com/the-coder-alchemist/CC-coursework/commit/9450d0c6b76942d972b42a144aa7b26861b79baa
date 
commited: oct 22, 2026


first milestone to create the datamodel, schema and fastapi connection to the database with get and post for the content of the initial post and some validation for the inital post such as no white space for the title or body, expiry date can't be less that current time or topic should be in the allowed topic list. 
commited oct 27, 2026
link:
commit: 

----
run test in tests folder for validation python -m pytest
need to set the JWT_SECRET environment variable in the terminal session before launching Uvicorn.
on powershell
$env:JWT_SECRET="super-secret-key-that-is-at-least-32-characters-long"
uvicorn main:app --reload
then do different test on http://127.0.0.1:8000/docs
on the browser, make sure to authorice with token to be able to navigate to other functions such as post or comment for a specific user, once ready to test another user, then log out, and register or log in with another user and authorize again
## Decisions

## Problems

## Commit Links

Create development-log.md in the root of your repository. Update, commit and push it as you work, with at least one entry for each of the five milestones.

Each entry should briefly record the date, work completed, a key decision or problem, related commit links, and any sources or permitted assistance used. For permitted AI assistance, identify the tool and purpose; keep prompts and outputs private.

The log supports your existing development evidence and carries no additional marks. It does not replace the report milestone table or Moodle declaration.