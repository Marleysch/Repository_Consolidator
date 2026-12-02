import subprocess
from pathlib import Path
from tkinter import *
from tkinter import ttk
import tkinter as tk


def run_cmd(command):
    """
    Runs a command in the Windows Command Prompt and returns its output.
    Handles errors gracefully.
    """

    try:
        # Run the command in cmd, capture output and errors
        result = subprocess.run(
            command,
            shell=True,               # Allows running cmd commands directly
            capture_output=True,      # Capture stdout and stderr
            text=True                  # Decode output as string
        )

        # Display results
        if result.stderr:
            print("Error:\n", result.stderr)

        return result.returncode, result.stdout

    except Exception as e:
        print(f"Failed to run command: {e}")
        return -1, ""


def generate_repo_list(repos_raw):
    """
    Takes raw output of "gh repo list" cmd and cleans it to create a list of repo paths
    """
    repos_raw = repos_raw.split("\n")
    repos = []
    for repo in repos_raw:
        repos.append(repo.split("\t")[0])
    repos.pop()
    return repos


def user_selected_repos(all_repos):
    """
    Use Tkinter to create a list of all user repos and a checkbox next to them. 
    User will check which repos they would like consolidated.
    INPUT: String of remote repository links and info
    OUTPUT: List of remote repository links
    """
    root = Tk()
    frm = ttk.Frame(root, padding=10)
    frm.grid()

    trackers = []
    for i, repo in enumerate(all_repos):
        tracker = tk.IntVar()
        trackers.append(tracker)
        value = ttk.Checkbutton(frm, variable=tracker)
        value.grid(column=1, row=i)
        ttk.Label(frm, text=repo).grid(column=0, row=i)

    ttk.Button(frm, text="Confirm", command=root.destroy).grid(column=0, row=i+1)
    root.mainloop()

    selected_repos = []
    for i in range(len(all_repos)):
        if trackers[i].get():
            selected_repos.append(all_repos[i])

    return selected_repos


def find_local_selected_repos(selected_repos):
    """
    Of the selected repos, finds which ones currently exist locally
    INPUT: List of remote repository links
    OUTPUT: Paths to selected repositories that exist locally 
    """
    for i in range(len(selected_repos)):
        path_split = selected_repos[i].split("/")
        selected_repos[i] = path_split[-1]
    print(selected_repos)

    local_repos = run_cmd("dir C:\\Users\\marle\\GitHub\\.git /s /b /a:h")
    local_repos = local_repos[1].split("\n")
    local_repos.pop()
    local_selected_repos = []
    for repo in local_repos:
        exit_code, remote = run_cmd(f"cd {repo} & git remote -v")
        link = remote.split(' ')[1]
        remote_name_with_git = link.split('/')[4]
        remote_name = remote_name_with_git.split('.')[0]
        if remote_name in selected_repos:
            local_selected_repos.append(repo.removesuffix('\\.git'))
    return local_selected_repos


if __name__ == "__main__":

    #get all repositories from github account and clean them into a list
    exit_code, output = run_cmd("gh repo list")
    repos = generate_repo_list(output)

    #generate a tkinter window. List of repos with checkboxes used to select which repos to be consolidated
    selected_repos = user_selected_repos(repos)

    #finds which of selected repos exist locally and puts their paths into a list
    local_selected_repos = find_local_selected_repos(selected_repos)
    print(local_selected_repos)

    #asks for root directory for repos to be consolidated(Make it a repository here?)
    root = Path(input("Enter path to your desired root folder (folder doesn't have to exist). All of your local selected repos will be moved here: ").strip())
    root.mkdir(parents=True, exist_ok=True)
    print(root)

    print("path created")

    #for each local repo, remove its .git folder, making it not a repo, and move it into new root folder
    # for path in local_selected_repos:
    #     run_cmd(f"cd {path} & rmdir /s /q .git")
    #     run_cmd(f'move {path} {root}')
    # run_cmd("gh repo delete owner/repo")