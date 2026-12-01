import os
import pandas as pd
from pathlib import Path
import shutil
import subprocess

# file extensions corresponding to the languages studied here
lang_extns = {
    ".go", ".ts", ".tsx", ".sh", ".js", ".java", ".py",
    ".cpp", ".hpp", ".rb", ".r", ".m", ".dart", ".scala",
    ".cs", ".erl", ".hrl", ".c", ".h", ".ex", ".exs", ".php"
}

# read repo urls from file from prev steps
with open("apache-repos", "r") as f:
    repo_urls = f.read().splitlines()

# get commits from master branch excluding merge commits
if not os.path.isdir("repos"): os.makedirs("repos", exist_ok = True)
for repo in repo_urls:
    # skip if this step is already done
    name = repo.split("/")[-1]
    if Path(f"./data/{name}.csv").is_file(): continue
    print(name)

    # clone the repository
    if not os.path.isdir(f"repos/{name}.git"):
        subprocess.run(
            ["git", "clone", "--bare", f"{repo}.git"],
            cwd = "./repos", start_new_session = True,
            stdout = subprocess.DEVNULL
        )

    # check which is the primary branch

    # count number of commits on primary branch since 2022, when these tools became prevalent
    count = subprocess.run(
        ["git", "rev-list", "--all", "--no-merges", "--count", "--since=\"2022-01-01\""], 
        cwd = f"./repos/{name}.git", capture_output = True
    )
    count = int(count.stdout.decode())

    # get full list of commits and iterate through
    log = subprocess.run(
        ["git", "log", f"-{count}", "--date=iso", "--no-merges", "--pretty=format:%h%x1f%ad%x1f%s%x1f%b%x1e"], 
        cwd = f"./repos/{name}.git", stdout = subprocess.PIPE
    )

    df = pd.DataFrame(columns=["repo", "hash", "mplc", "ai", "subject", "body"])
    commits = [commit.lstrip("\n") for commit in log.stdout.decode('utf-8').split("\x1e")]
    for commit in commits:
        l = commit.split("\x1f")
        if len(l) != 4: continue # bruh

        hash = l[0]
        date = l[1]
        subj = l[2]
        body = l[3]

        # check files edited to determine file extensions
        edited = subprocess.run(
            ["git", "show", "--name-only", hash, "--pretty=format:"],
            cwd = f"./repos/{name}.git", stdout = subprocess.PIPE
        )
        extensions = set([Path(file.lstrip("\n")).suffix for file in edited.stdout.decode("utf-8").split("\n")])

        # check whether commit is an MPLC based on the extensions
        mplc = len(extensions & lang_extns) >= 2

        # determine whether commit was AI-generated based on labels in its body
        ai_authors = [
            "Co-authored-by: Copilot", "Co-Authored-By: Claude", "Co-authored-by: Cursor", "Co-authored-by: Codex",
            "Assisted by: OpenAI", "Assisted by: Copilot", "Assisted by: Claude", "Assisted by: Cursor",
            "Assisted-by: gpt", "Assisted-by: Claude", "Assisted-by: Copilot", "Assisted-by: Cursor",
            "Generated-by:", "🤖 Generated with"
        ]
        ai_authored = any(ai in body for ai in ai_authors)

        # add this commit to the dataframe
        df.loc[len(df)] = [name, hash, mplc, ai_authored, subj, body]

    # save into file
    df.to_csv(f"data/{name}.csv", index=False)