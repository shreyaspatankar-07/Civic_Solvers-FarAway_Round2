"""
GitHub REST API Auto-Deployment Script for Civic Solvers
========================================================
Uploads/commits all project files directly to:
https://github.com/shreyaspatankar-07/Civic_Solvers-FarAway_Round2
"""

import os
import sys
import base64
import requests

REPO_OWNER = "shreyaspatankar-07"
REPO_NAME = "Civic_Solvers-FarAway_Round2"
BRANCH = "main"
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

# Files and directories to deploy
DEPLOY_PATHS = [
    "app.py",
    "requirements.txt",
    ".streamlit/config.toml",
    "pages/Local_Post.py",
    "src/__init__.py",
    "src/agents.py",
    "data/complaints.json",
    "data/blockchain_ledger.json",
    "local_post/__init__.py",
    "local_post/app.py",
    "local_post/data/posts.json",
    "tests/test_pipeline.py",
    "tests/test_automated_protection.py",
    "tests/test_cases.json",
    "tests/automated_protection_tests.json",
]


def get_file_sha(file_path: str, token: str) -> str:
    """Gets SHA of existing file in repo if it exists."""
    url = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/contents/{file_path}?ref={BRANCH}"
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
    }
    r = requests.get(url, headers=headers)
    if r.status_code == 200:
        return r.json().get("sha")
    return None


def upload_file(rel_path: str, token: str) -> bool:
    """Uploads or updates a single file in the GitHub repo."""
    abs_path = os.path.join(PROJECT_ROOT, rel_path)
    if not os.path.exists(abs_path):
        print(f"⚠️ Skipping missing file: {rel_path}")
        return False

    with open(abs_path, "rb") as f:
        content_bytes = f.read()

    b64_content = base64.b64encode(content_bytes).decode("utf-8")
    sha = get_file_sha(rel_path, token)

    url = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/contents/{rel_path}"
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
    }
    payload = {
        "message": f"feat: deploy {rel_path} to unified Streamlit cloud build",
        "content": b64_content,
        "branch": BRANCH,
    }
    if sha:
        payload["sha"] = sha

    r = requests.put(url, json=payload, headers=headers)
    if r.status_code in [200, 201]:
        print(f"✅ Successfully committed: {rel_path}")
        return True
    else:
        print(f"❌ Failed to commit {rel_path}: {r.status_code} - {r.text}")
        return False


def main():
    token = os.environ.get("GITHUB_TOKEN")
    if len(sys.argv) > 1:
        token = sys.argv[1]

    if not token:
        print("Usage:")
        print("  python deploy_to_github.py <YOUR_GITHUB_PERSONAL_ACCESS_TOKEN>")
        print("Or set GITHUB_TOKEN environment variable.")
        return

    print(f"Starting upload to https://github.com/{REPO_OWNER}/{REPO_NAME} on branch '{BRANCH}'...")
    success_count = 0
    for path in DEPLOY_PATHS:
        if upload_file(path, token):
            success_count += 1

    print(f"\nDeployment Complete! {success_count}/{len(DEPLOY_PATHS)} files committed to GitHub.")
    print(f"Monitor live Streamlit build at: https://civicsolvers.streamlit.app/")


if __name__ == "__main__":
    main()
