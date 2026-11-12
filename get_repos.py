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
# searching for co-authored-by tags from Claude, Copilot, Cursor
repo_names = []
for repo in r.json()["items"]:
    print("hi")

# write resulting repos for data analysis into their own file
with open("./repos", "w") as f:
    f.write("\n".join(repo_names))
