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



if __name__ == "__main__":


    exit_code, output = run_cmd("gh repo list")
    repos = generate_repo_list(output)

    selected_repos = user_selected_repos(repos)

    for i in range(len(selected_repos)):
        path_split = selected_repos[i].split("/")
        selected_repos[i] = path_split[-1]
    print(selected_repos)

    local_repos = run_cmd("dir C:\\Users\\marle\\GitHub\\.git /s /b /a:h")
    local_repos = local_repos[1].split("\n")
    local_repos.pop()
    for i in range(len(local_repos)):
        path_split = local_repos[i].split("\\")
        local_repos[i] = path_split[-2]
    print(local_repos)
    # root = Path(input("Enter path to your desired root folder (folder doesn't have to exist). All of your local selected repos will be moved here: ").strip())
    # root.mkdir(parents=True, exist_ok=True)