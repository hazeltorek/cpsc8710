import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt

names = []
commits = []
mplcs = []

ai_single = []

for f in Path("data/").glob("*.csv"):
    if not f.is_file(): continue
    df = pd.read_csv(f"./data/{f.name}")

    names.append(f.name.split(".")[0])
    commits.append(len(df))
    mplcs.append(df["mplc"].sum())
    ai_single.append(len(df[(~df["mplc"]) & df["ai"]]))

print(names)
print(commits)
print([int(m) for m in mplcs])
print(sum([int(n) for n in ai_single]))

# double bar graph of cyclomatic complexities on each project
fig, ax = plt.subplots(layout='constrained')
res = ax.grouped_bar({"all commits": commits, "MPLCs": mplcs}, tick_labels = names)
    
ax.set_title('Total commits and MPLCs in each repository')
ax.legend()

plt.show()