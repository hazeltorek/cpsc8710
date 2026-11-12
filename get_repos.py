from datetime import datetime, timedelta
import pandas as pd
import requests

# pull github token from file
with open("./token", "r") as f:
    token = f.readline().strip()

# request to GitHub API
# find repos with lots of stars and right langs and add to list
url = "https://api.github.com/search/repositories?q=stars:>1000+language:Java+is:public&per_page=100&sort=stars&page=1"
r = requests.get(url, auth = ("token", token))

# loop thru to check lang and how many commits are co-authored by AI tools
ai_authors = ["claude", "cursoragent", "Copilot"]
repo_urls = []
for result in r.json()["items"][:1]:
    # check whether the right language combination is present
    languages = requests.get(result["languages_url"], auth = ("token", token))
    if not("C" in (langs := languages.json().keys()) or "C++" in langs):
        print(f"skipped {result["full_name"]} because of lang combination")
        continue

    # check whether Claude, Cursor, Copilot are in the top 100 contributors to the repo
    # TODO: should this be over all time or last year?
    

    # contributors = requests.get(f"{result["contributors_url"]}?per_page=100", auth = ("token", token))
    # print([a in [c["login"] for c in contributors.json()] for a in ai_authors])

    # if any(a in [c["login"] for c in contributors.json()] for a in ai_authors):
    #     print(f"{result["full_name"]} has ai commits")
    #     repo_urls.append(result["html_url"])

print("\nREPOS")
print(repo_urls)

# write resulting repos for data analysis into their own file
with open("./repos", "w") as f:
    f.write("\n".join(repo_urls))
