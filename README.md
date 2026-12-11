# Understanding LLM-Authored Multi-Language Commits

This repository contains the data and code for my course project for CPSC 8710: Foundations of Software Engineering at Clemson University, which is an empirical case study of Apache projects to understand the prevalence and impact of LLM-authored commits that edit files across multiple source languages.

### Setup

To install all the necessary requirements, set up a new virtual environment and download the required dependencies. These instructions are for Windows but the process should be similar for macOS and Linux and is documented.

```bash
python -m venv .venv
.venv\Scripts\activate.bat
```

Then, run `get_commits.py` to gather data on each of the repositories listed in `apache-repos` and store it as individual CSV files for each repo in the `data/` directory.

```bash
python get_commits.py
```

After this, you can run the scripts for RQ1 and RQ2, which will automatically print out the data and the results of the relevant statistical tests. This data is used in Figures 2, 3, and 4 in the paper.

```bash
python rq1.py
python rq2.py
```

Additionally, running `total_commits.py` will print out the data used for Figure 1 in the paper.

```bash
python total_commits.py
```