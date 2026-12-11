import matplotlib.pyplot as plt
import numpy as np
import os
import pandas as pd
from scipy.stats import chisquare

plt.rcParams['font.size'] = 14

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

    total_mplc = 0
    total_ai = 0
    for repo_url in repo_urls:
        name = repo_url.split("/")[-1]
        df = pd.read_csv(f"./data/{name}.csv")

        # get numbers of AI-authored and human-authored MPLCs
        mplc = df["mplc"].sum()
        ai = (df["mplc"] & df["ai"]).sum()
        total_mplc += mplc
        total_ai += ai

        repo_names.append(name)
        repo_proportions["ai"].append(ai / mplc)
        repo_proportions["human"].append(1 - (ai / mplc))

    print(f"Total MPLCs: {total_mplc}")
    print(f"Total AI MPLCs: {total_ai}")

    # double bar graph, with bars for ai and human
    fig, ax = plt.subplots(layout='constrained')
    res = ax.grouped_bar(repo_proportions, tick_labels = repo_names)
    
    ax.set_title('Proportions of AI-authored and human-authored MPLCs')
    ax.legend()

    plt.show()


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

# research question 2
# is there an association between proportion of MPLCs that are AI-authored and topics?
def rq2():
    with open("apache-repos", "r") as f:
        repo_urls = f.read().splitlines()

    # actual is avg count of LLM MPLCs in topic
    actual = {
        "middleware": [],
        "provisioning": [],
        "data processing": [],
        "data storage and analytics": [],
        "database": [],
        "security": []
    }

    # expected in avg count of MPLCs in topic
    expected = {
        "middleware": [],
        "provisioning": [],
        "data processing": [],
        "data storage and analytics": [],
        "database": [],
        "security": []
    }

    for repo_url in repo_urls:
        name = repo_url.split("/")[-1]
        df = pd.read_csv(f"./data/{name}.csv")

        # get proportion of AI-authored MPLCs
        mplc = df["mplc"].sum()
        ai = (df["mplc"] & df["ai"]).sum()

        # update list of proportions for that topic
        topic = topics[name]
        actual[topic].append(ai)
        expected[topic].append(mplc)

    # average counts on each topic
    actual_avg = []
    expected_avg = []
    for topic in actual.keys():
        actual_avg.append(sum(actual[topic]) / len(actual[topic]))
        expected_avg.append(sum(expected[topic]) / len(expected[topic]))

    # normalize expected so sum(expected) ~= sum(actual)
    expected_normal = np.array(expected_avg) * (sum(actual_avg) / sum(expected_avg))
    
    # do statistical analysis   
    chisq = chisquare(f_obs = actual_avg, f_exp = expected_normal)
    print(f"Test statistic: {chisq.statistic}\nP-value: {chisq.pvalue}")

    # print data to use in pgfplots
    data = {"AI": actual_avg, "Normalized human": expected_normal}
    print(list(actual.keys()))
    print(data)
    
    # output a double bar graph with a bar for each topic
    fig, ax = plt.subplots(layout='constrained')
    res = ax.grouped_bar(data, tick_labels = list(actual.keys()))
    
    ax.set_title("Average count of AI-authored MPLCs by topic")
    #ax.xlabel("Repo topics")
    #ax.ylabel("Normalized counts of LLM- and human-authored MPLCs")
    ax.legend()

    plt.show()  

#rq1()
rq2()