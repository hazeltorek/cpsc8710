import os
import shutil
import subprocess

# read repo urls from file from prev steps
with open("final_repos", "r") as f:
    repo_urls = f.read().splitlines()

# get commits from master branch excluding merge commits
for repo in repo_urls:
    # clone the repository
    name = repo.split("/")[-1]
    subprocess.run(
        ["git", "clone", "--bare", f"{repo}.git"],
        start_new_session = True,
        stdout = subprocess.DEVNULL
    )

    # count number of commits on primary branch
    count = subprocess.run(["git", "rev-list", "--all", "--count"], cwd = f"./{name}.git", capture_output = True)
    count = int(count.stdout.decode())

    # get full list and dump commit log into log file
    if not os.path.isdir("commits"): os.makedirs("commits", exist_ok = True)
    with open(f"commits/{name}", "w") as f:
        commits = subprocess.run(
            ["git", "log", f"-{count}", "--date=iso", "--name-only", "--no-merges", "--pretty=format:'%h%x1f%ad%x1f%s%x1f%b%x1e'"], 
            cwd=f"./{name}.git", stdout = f
        )

    # delete the git repo
    shutil.rmtree(f"./{name}.git", ignore_errors = True)