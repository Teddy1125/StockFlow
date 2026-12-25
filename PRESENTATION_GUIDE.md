# StockFlow Presentation Guide

A step-by-step script for demonstrating Git and GitHub with the StockFlow
application. Each milestone lists the exact commands to type, what each
command does, and what the audience should see.

This guide grows with the project. Milestones 1 and 2 and the general feature
workflow are complete below. The detailed steps for each later milestone are
added when that milestone is built.

## Contents

1. [Local Git and remote GitHub](#1-local-git-and-remote-github)
2. [Before the presentation](#2-before-the-presentation)
3. [Milestone 1: Initial application](#3-milestone-1-initial-application)
4. [The feature branch workflow](#4-the-feature-branch-workflow)
5. [Milestone 2: Product management](#5-milestone-2-product-management)
6. [Upcoming milestones](#6-upcoming-milestones)

---

## 1. Local Git and remote GitHub

Git and GitHub are two different things, and beginners often mix them up.

**Git** is a program on your computer. It records snapshots of your project
(called commits) in a hidden `.git` folder inside the project. It works
without internet and without any account.

**GitHub** is a website that stores a copy of your Git project online so that
other people can see it, review it and contribute to it.

A useful comparison: Git is like saving versions of a document on your own
laptop. GitHub is like the shared drive where the team keeps the official
copy.

| Happens on your computer (local Git) | Happens on GitHub (remote) |
|--------------------------------------|----------------------------|
| `git init` creates a repository | Creating the online repository |
| `git add` chooses changes to save | Pull requests |
| `git commit` saves a snapshot | Code review and comments |
| `git switch` moves between branches | Merging a pull request |
| `git merge` combines branches | Issues and project boards |
| `git log` shows history | |

Three commands connect the two worlds:

| Command | Direction | Meaning |
|---------|-----------|---------|
| `git push` | Computer to GitHub | Upload my commits |
| `git pull` | GitHub to computer | Download and apply new commits |
| `git clone` | GitHub to computer | Download a whole project for the first time |

Key point for the audience: **a commit is not visible to anyone else until
you push it.** Committing saves locally. Pushing shares.

---

## 2. Before the presentation

Do these once, before the audience arrives.

**Check the tools**

```
python --version
git --version
```

**Tell Git who you are** (needed once per computer, otherwise the first
commit fails):

```
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config --global init.defaultBranch main
```

The last line makes new repositories start on a branch called `main`.

**Install the application**

```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Restore the sample data and check that everything works**

```
python reset_demo.py
pytest
streamlit run app.py
```

**Practical tips**

- Sign in to GitHub in the browser beforehand.
- Increase the terminal and editor font size, and the browser zoom to 110-125%.
- Keep two terminals open: one running `streamlit run app.py`, one for Git.
- The app refreshes by itself when files change, so after `git switch` the
  browser shows that branch's version within a second or two. If it ever
  looks stale, press `F5`.

---

## 3. Milestone 1: Initial application

**Goal:** turn a folder of files into a Git repository, save the first
commit, and publish it to GitHub.

**What the application does at this point**

- Dark sidebar with two pages: Dashboard and Products
- Dashboard with four metric cards
- Products page listing 20 sample products with a colored status column

### Step 1: Show the application

```
streamlit run app.py
```

Walk through both pages. Point out that the folder is not yet under version
control: there is no history and no way to undo a mistake.

### Step 2: Create the repository (local)

```
git init -b main
```

Creates the hidden `.git` folder. The project is now a Git repository with a
branch called `main`. Nothing is saved yet.

```
git status
```

Lists every file as "untracked": Git sees the files but is not recording
them. Point out what is missing from the list: `.venv/` and the database
file. They are excluded by `.gitignore`.

Open `.gitignore` and explain: generated files, local databases and
installed packages do not belong in version control, because they can be
recreated and would only add noise.

### Step 3: Stage the files (local)

```
git add .
git status
```

`git add` moves changes to the staging area, the list of what goes into the
next commit. `git status` now shows the files in green under "Changes to be
committed". Staging lets you choose exactly what each commit contains.

### Step 4: Create the first commit (local)

```
git commit -m "feat: initialize inventory management application"
```

Saves a permanent snapshot of the staged files with a message describing it.

```
git log --oneline
```

Shows the history: one commit, with a short identifier (the hash) and the
message.

Explain the message format: `feat:` marks a new feature, `fix:` a bug fix,
`docs:` a documentation change. A consistent prefix makes history easy to
scan.

### Step 5: Create the repository on GitHub (remote)

In the browser:

1. Go to https://github.com/new
2. Repository name: `stockflow`
3. Choose Public or Private
4. Leave "Add a README", ".gitignore" and "license" **unchecked**. The
   project already has these files, and adding them on GitHub would create
   a second, conflicting history.
5. Click **Create repository**

GitHub now shows an empty repository and its address.

### Step 6: Connect and push (local to remote)

```
git remote add origin https://github.com/<your-username>/stockflow.git
```

Tells the local repository where its online copy lives. `origin` is simply
the conventional nickname for that address.

```
git remote -v
```

Confirms the address was saved.

```
git push -u origin main
```

Uploads the `main` branch to GitHub. The `-u` flag links the local branch to
the remote one, so from now on a plain `git push` or `git pull` is enough.
Git may open a browser window asking you to sign in the first time.

Refresh the GitHub page. The files, the README and the commit message are
now visible online.

### What to tell the audience

- A repository is a project folder plus its complete history.
- `add` then `commit` is the basic rhythm of Git: choose, then save.
- Everything up to `git push` happened only on this computer.
- `main` should always contain a working application. Every new feature from
  here on is built on its own branch.

---

## 4. The feature branch workflow

Milestones 2 to 6 all follow this same loop. Only the branch name and the
commit message change.

### Step 1: Start from an up-to-date main (local)

```
git switch main
git pull
```

Moves to `main` and downloads anything merged on GitHub since last time.

### Step 2: Create a feature branch (local)

```
git switch -c feature/product-management
```

Creates a new branch and moves to it. A branch is an independent line of
work: changes made here do not affect `main` until they are merged.

### Step 3: Make the change, then review it (local)

```
git status
git diff
```

`git status` lists which files changed. `git diff` shows the exact lines
added (green, `+`) and removed (red, `-`).

### Step 4: Commit (local)

```
git add .
git commit -m "feat: implement product management operations"
```

### Step 5: Push the branch (local to remote)

```
git push -u origin feature/product-management
```

The branch now exists on GitHub, but `main` is unchanged.

### Step 6: Open a pull request (remote)

1. Open the repository on GitHub. A yellow banner offers
   **Compare & pull request**. Click it.
2. Check the direction: base `main`, compare `feature/product-management`.
3. Write a title and a short description of what changed and how to test it.
4. Click **Create pull request**.
5. Open the **Files changed** tab and walk through the diff.

A pull request is a proposal: "please pull my branch into main". It is where
teammates review the code and discuss it before it becomes part of the
product.

### Step 7: Merge the pull request (remote)

1. Click **Merge pull request**, then **Confirm merge**.
2. Click **Delete branch** to remove the branch from GitHub.

### Step 8: Update your computer (remote to local)

```
git switch main
git pull
git branch -d feature/product-management
git log --oneline --graph
```

`git pull` brings the merged work down to the local `main`. `git branch -d`
deletes the local branch, which is no longer needed. `git log --graph` draws
the history, showing where the branch split off and rejoined.

---

## 5. Milestone 2: Product management

**Goal:** build a feature on its own branch, publish the branch, and merge it
through a pull request. This is the first complete trip around the workflow
in section 4.

The commands below use the names in this repository: the stable branch is
`master` and the feature branch is `product_management`.

**What changes in the application**

- The Products page gains three buttons: **Add product**, **Edit**, **Delete**
- The table has a checkbox on each row. Selecting a row enables Edit and Delete
- Add and Edit open a form in a dialog
- Delete asks for confirmation first
- Invalid input is rejected with a clear message
- A short confirmation appears after every change

**What changes in the code**

| File | Change |
|------|--------|
| `inventory.py` | `validate_product`, `add_product`, `update_product`, `delete_product` |
| `app.py` | The form, the three dialogs and the action buttons |
| `tests/test_inventory.py` | 18 new tests for adding, validating, editing and deleting |

### Step 1: Show where you are (local)

```
git branch
git status
```

`git branch` lists the branches and marks the current one with `*`.
`git status` shows the three modified files in red: changed, but not yet
staged.

### Step 2: Demonstrate the feature

With the app running, on the Products page:

1. Click **Add product**. Enter SKU `ELE-001` and any name, then submit.
   The app refuses: "SKU ELE-001 is already used by Dell 27-inch Monitor."
2. Change the SKU to `ELE-006`, name `Portable Projector`, price `349.50`,
   quantity `7`, minimum `3`. Submit. The count goes from 20 to 21 and the
   new product is at the bottom of the table.
3. Tick the row for **External SSD 1TB** (Low Stock). Click **Edit**, change
   the minimum stock level from `10` to `2`, and save. Its status turns from
   Low Stock to In Stock, because 6 is now above the minimum.
4. Tick **HD Webcam 1080p**. Click **Delete**, read the confirmation, and
   confirm. The count returns to 20.
5. Open the Dashboard. The four numbers have changed to match.

### Step 3: Review the change (local)

```
git diff --stat
git diff inventory.py
```

`--stat` gives a summary: which files changed and by how many lines.
`git diff inventory.py` shows the new functions in green. Scroll to
`delete_product` and point out that it runs `UPDATE ... SET is_active = 0`
rather than `DELETE`: the product is hidden, not erased. Press `q` to leave
the diff.

### Step 4: Run the tests (local)

```
pytest
```

Expect `28 passed`. Tests are the evidence that the feature works, and they
will warn us if a later change breaks it.

### Step 5: Commit (local)

```
git add .
git status
git commit -m "feat: implement product management operations"
git log --oneline --graph --all
```

The log now shows `product_management` one commit ahead of `master`.

Now prove that the feature exists only on this branch:

```
git switch master
```

The browser refreshes and the three buttons are gone: `master` still holds
the Milestone 1 application. The product you added is still in the table,
because the database is not part of Git.

```
git switch product_management
```

The buttons are back. Switching branches swaps the files on disk, which is
why it is safest to commit before switching.

### Step 6: Push (local to remote)

If `master` has not been uploaded yet, push it first. A pull request needs
the base branch to exist on GitHub:

```
git push -u origin master
```

Then push the feature branch:

```
git push -u origin product_management
```

### Step 7: Pull request and merge (remote)

Follow steps 6 and 7 of section 4 with base `master` and compare
`product_management`. A good description for this pull request:

```
Adds product management to the Products page.

- Add, edit and delete products from dialogs
- Deleting hides the product but keeps its record
- Validation: required fields, unique SKU, no negative values
- 18 new tests

How to test: run the app, open Products, add a product with SKU ELE-001
and confirm the duplicate is rejected.
```

In the **Files changed** tab, show that reviewers can comment on a single
line. Then merge and delete the branch on GitHub.

### Step 8: Update your computer (remote to local)

```
git switch master
git pull
git branch -d product_management
git log --oneline --graph
```

The browser refreshes and `master` now has the buttons.

Before the next milestone, restore the sample data:

```
python reset_demo.py
```

### What to tell the audience

- The feature was built without touching the stable branch. Anyone using
  `master` was unaffected until the merge.
- The database file is not in Git, so it does not change when you switch
  branches. Only the code does.
- A pull request is a conversation about a change before it is accepted.
- Deleting data is rarely a true delete in business software. Hiding a
  record keeps the audit trail intact.
- Validation lives in `inventory.py`, not in the form, so the same rules
  apply no matter how the function is called. That is also what makes it
  testable.

---

## 6. Upcoming milestones

| Milestone | Branch | Commit message |
|-----------|--------|----------------|
| 3. Stock transactions | `feature/stock-transactions` | `feat: add stock movement and transaction history` |
| 4. Dashboard visualization | `feature/dashboard-charts` | `feat: enhance dashboard with inventory analytics` |
| 5. Search and filters | `feature/product-search` | `feat: add product search and filtering` |
| 6. Reports | `feature/inventory-reports` | `feat: add inventory reports and CSV export` |
| 7. Bug fix demonstration | `bugfix/stock-validation` | `fix: prevent stock withdrawals exceeding available inventory` |
| 8. Merge conflict demonstration | `feature/dashboard-title`, `feature/dashboard-branding` | Two competing edits to the same line |

Sections still to be added as the milestones are built:

- Expected application changes for each milestone
- Bug fix demonstration (failing test first, then the fix)
- Merge conflict demonstration
- Exploring history with `git log`, `git show` and `git blame`
- Undoing a change safely with `git revert`
