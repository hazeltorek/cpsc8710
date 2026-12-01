import matplotlib.pyplot as plt
import os
import pandas as pd

# research question 1
# is there a difference between the proportion of AI-authored MPLCs and human-authored MPLCs?
def rq1():
    with open("apache-repos", "r") as f:
        repo_urls = f.read().splitlines()

    repo_names = []
    repo_proportions = {
        "ai": [],
        "human": []
    }

    for repo_url in repo_urls:
        name = repo_url.split("/")[-1]
        df = pd.read_csv(f"./data/{name}.csv")

        # get numbers of AI-authored and human-authored MPLCs
        mplc = df["mplc"].sum()
        ai = (df["mplc"] & df["ai"]).sum()

        repo_names.append(name)
        repo_proportions["ai"].append(ai / mplc)
        repo_proportions["human"].append(1 - (ai / mplc))

    # double bar graph, with bars for ai and human
    fig, ax = plt.subplots(layout='constrained')
    res = ax.grouped_bar(repo_proportions, tick_labels = repo_names)
    
    ax.set_title('Proportions of AI-authored and human-authored MPLCs')
    ax.legend()

    plt.show()


# research question 2
# is there an association between proportion of MPLCs that are AI-authored and topics?
def rq2():
    with open("apache-repos", "r") as f:
        repo_urls = f.read().splitlines()

    # proportion of AI-authored MPLCs in each topic
    proportions = {
        "middleware": [],
        "provisioning": [],
        "data processing": [],
        "data storage and analytics": [],
        "database": [],
        "security": []
    }

    # manual repo topic classification: GH has incomplete data
    topics = {
        "airavata": "middleware",
        "ambari": "provisioning",
        "beam": "data processing",
        "carbondata": "data storage and analytics",
        "cloudstack": "provisioning",
        "ignite": "database",
        "couchdb": "database",
        "impala": "data storage and analytics",
        "kylin": "data storage and analytics",
        "thrift": "middleware",
        "kafka": "data processing",
        "ranger": "security",
        "spark": "data processing",
        "zeppelin": "data processing"
    }

    for repo_url in repo_urls:
        name = repo_url.split("/")[-1]
        df = pd.read_csv(f"./data/{name}.csv")

        # get proportion of AI-authored MPLCs
        mplc = df["mplc"].sum()
        ai = (df["mplc"] & df["ai"]).sum()

        # update list of proportions for that topic
        topic = topics[name]
        proportions[topic].append(ai / mplc)

    # output a bar graph with a bar for each topic
    categories = proportions.keys()
    values = [sum(proportions[c]) / len(proportions[c]) for c in categories]
    
    plt.bar(categories, values)
    plt.title("Average proportion of AI-authored MPLCs by topic")
    plt.xlabel("Repo topics")
    plt.ylabel("Percentage of MPLCs that are AI-authored")

    plt.show()        

# research question 2
# do issues addressed by AI-authored MPLCs have higher reopen rates?
# are AI-authored MPLCs more likely to introduce bugs than human-authored?
def rq3():
    pass

rq1()
# rq2()
