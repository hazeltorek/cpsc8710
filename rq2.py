from datetime import datetime
from git import Repo, GitCommandError
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path
from pydriller import Repository, Git

import statsmodels.api as sm
from statsmodels.formula.api import ols

# commit annotations that appear on LLM-authored commits
ai_authors = [
    "Co-authored-by: Copilot", "Co-Authored-By: Claude", "Co-authored-by: Cursor", "Co-authored-by: Codex",
    "Assisted by: OpenAI", "Assisted by: Copilot", "Assisted by: Claude", "Assisted by: Cursor",
    "Assisted-by: gpt", "Assisted-by: Claude", "Assisted-by: Copilot", "Assisted-by: Cursor",
    "Generated-by:", "🤖 Generated with"
]

with open("apache-repos", "r") as f:
        repo_urls = f.read().splitlines()

repo_names = []
repo_complexity_deltas = {
    "ai": [],
    "human": []
}

anova_data = pd.DataFrame(columns = ["repo", "ai", "complexity"])

for repo_url in repo_urls:
    name = repo_url.split("/")[-1]
    repo_names.append(name)
    df = pd.read_csv(f"./data/{name}.csv")

    # skip repo if it has no AI-authored MPLCs
    if (df["mplc"] & df["ai"]).sum() == 0: continue
    print(name)

    # use PyDriller to find cyclomatic complexity delta of AI-authored vs human-authored commits
    ai_complexity = []
    human_complexity = []

    # hashes for sample of AI-authored commits and a random sample of human-authored of the same size
    ai_count = (df["ai"] & df["mplc"]).sum()
    ai_commits = set(df[df["ai"] & df["mplc"]]["hash"])
    human_commits = set(df[~df["ai"] & df["mplc"]]["hash"])

    try:
        short_hashes = ai_commits.union(human_commits)
        for commit in Repository(repo_url, since = datetime(2022, 1, 1)).traverse_commits():
            # only check commits that match hashes in the dataframe
            if not any(commit.hash.startswith(short) for short in short_hashes): continue

            complexity_deltas = []
            for file in commit.modified_files:
                # make sure Lizard can analyze this file type
                if not file.language_supported: continue

                # get new cyclomatic complexity
                after = file.complexity

                # get previous cyclomatc complexity by summing over methods
                before = sum(method.complexity for method in file.methods_before)
                
                if after is None or before is None: continue
                complexity_deltas.append(after - before)

            if len(complexity_deltas) == 0: continue

            # add to the appropriate list
            ai_authored = any(ai in commit.msg for ai in ai_authors)
            total = sum(complexity_deltas)
            anova_data.loc[len(anova_data)] = [name, ai_authored, total]
    except GitCommandError as e:
        print(e)
        continue

# save to csv so it doesn't need to rerun
# anova_data.to_csv("rq2.csv", index = False)

# print out data for each repo
for repo in repo_names:
    print(f"{repo} AI: {anova_data[anova_data["ai"] & (anova_data["repo"] == repo)]["complexity"].mean()}")
    print(f"{repo} Human: {anova_data[(~anova_data["ai"]) & (anova_data["repo"] == repo)]["complexity"].mean()}")

# perform two-way ANOVA test
model = ols('complexity ~ C(repo) * C(ai)', data = anova_data).fit()
anova_table = sm.stats.anova_lm(model, typ=2)
print(anova_table)

# double bar graph of cyclomatic complexities on each project
# fig, ax = plt.subplots(layout='constrained')
# res = ax.grouped_bar(repo_complexity_deltas, tick_labels = repo_names)
    
# ax.set_title('Cyclomatic complexity deltas of AI- and human-authored MPLCs')
# ax.legend()

# plt.show()