# Git and GitHub through your first pull request
## Mentor: Chatgpt

**Anshu’s field notes · 02 of 03 · bedrock-core · 17 December 2026**

[Map](#map) · [Start](#start) · [Sync](#sync) · [Stage](#stage) · [Verify](#verify) · [Publish](#publish) · [Review](#review) · [Recovery](#recovery) · [Lab](#lab)

> When Git feels confusing, say which copy you’re looking at, which branch you’re on and which changes you want to keep.

**Your milestone.** [Issue #26](https://github.com/chandraphp/bedrock-core/issues/26) asked for an EventBus guide. You added a 307-line guide and one README link, tested four examples and opened [draft PR #45](https://github.com/chandraphp/bedrock-core/pull/45). The last screenshot showed two workflows awaiting maintainer approval and no merge conflicts. This records that moment. It makes no claim about later reviews or a merge.

Commands below assume Ubuntu in WSL and Bash. Each group is for a particular situation. You already pushed the branch. For the next step on this PR, skip to [Review](#review). Do not replay setup in an existing clone.

## Map

**Git** tracks snapshots locally. **GitHub** hosts repositories, issues, pull requests, reviews and automated checks. A commit works offline. Publishing that commit to a remote requires a connection and permission.

```mermaid
flowchart TD
    U["chandraphp/bedrock-core · upstream"] -->|"Fork on GitHub"| O["sillyisafk/bedrock-core · origin"]
    O -->|"Clone once"| L["WSL clone"]
    U -->|"Fetch upstream"| L
    L -->|"Push docs branch"| O
    O -->|"Propose changes via PR"| U
```

| Name | What it points to | Useful question |
|---|---|---|
| `origin` | Your fork in this setup | Where do I push? |
| `upstream` | Original project, configured by you | Where do I fetch project updates? |
| `main` | Your local main branch | What baseline do I have? |
| `upstream/main` | Local record of the original main branch at the last fetch | What upstream commit do I know? |
| `origin/main` | Local record of your fork’s main | Is my fork’s main different? |
| `docs/event-bus-guide` | Your local feature branch | Where am I committing? |
| `origin/docs/event-bus-guide` | Local record of the published branch | Which work has reached my fork? |
| `HEAD` | Usually points to the currently checked-out branch | What snapshot am I working from? |

`origin` and `upstream` are conventions. Always inspect their URLs. The **upstream branch** configured by `git push -u origin ...` is a tracking relationship, distinct from the remote named `upstream`. Your docs branch tracks a branch on **origin**.

### A safe first look in an unfamiliar terminal

```bash
pwd
git rev-parse --show-toplevel
git status -sb
git remote -v
git branch -vv
git log --oneline --decorate --graph -8 --all
```

Read from top to bottom. Check folder, root, working changes, URLs, tracking relationship and recent history. These commands inspect local state. They do not fetch updates. Use `q` to leave a pager showing `(END)`. A prompt such as `(.venv)` describes Python, while `git branch --show-current` describes Git.

## Start

### Before writing code

1. Read the issue, acceptance criteria, comments and linked PRs. Ask whether someone is already working on it. “A draft PR is welcome” gives you a clear invitation. Formal assignment is a separate action.
2. Read `CONTRIBUTING.md`, the code of conduct, README and PR template. This project also requested the Evidence Log. It explained why the event bus was promoted while Workflow remained internal.
3. Define a small result. For #26 it was a guide under `docs/`, tested examples and a link in the README documentation list. No public symbol was added. The new-API ADR and external-validation requirements did not apply.
4. Fork on GitHub under your own account. A fork is hosted. A clone is local. A branch is a movable pointer in a repository. These have different jobs.

### Recreate the setup in a fresh workspace only

```bash
mkdir -p ~/OpenSource
cd ~/OpenSource
git clone https://github.com/sillyisafk/bedrock-core.git
cd bedrock-core
git remote add upstream https://github.com/chandraphp/bedrock-core.git
git fetch upstream
git switch -c docs/event-bus-guide upstream/main --no-track
code .
```

Pick a new, descriptive branch name for each new issue. For an existing local branch use `git switch docs/event-bus-guide` without `-c`. The fresh-clone example starts from the fetched upstream snapshot without tracking the maintainer’s main. You can set tracking when pushing. Creating the branch before adding the remote was harmless in your original session. Its starting commit still mattered.

### WSL, interpreters and dependencies

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -c 'import sys, bedrock_core; print(sys.executable); print(bedrock_core.__file__)'
```

| Piece | Meaning |
|---|---|
| `python3 -m venv .venv` | Create a local environment once |
| `source …/activate` | Change the current Bash shell's PATH for this session |
| `python -m pip` | Run pip belonging to that interpreter |
| `-e` | Editable installation so changes to the imported source can be seen during development |
| `.` | Install the package in the current directory |
| `[dev]` | Request the project’s development extras |
| Quotes | Stop the shell interpreting brackets as filename patterns |

Reopen a terminal? Activate again. Existing environment? No need to recreate. Choose the same WSL interpreter in VS Code. Windows paths like `Scripts\Activate.ps1` belong to a Windows environment. If imports fail, compare `pwd`, `which python` and `python -m pip --version`. Read the Python version constraint in `pyproject.toml` before changing interpreters.

Your practice file was one directory above the repo. From `~/OpenSource/bedrock-core` use `python ../test_examples.py`. From `~/OpenSource` use `python test_examples.py`. The same file, different starting directories.

## Sync

### Why was the examples folder missing?

Your local history showed `b13c249`. After fetching, the tree for `upstream/main` contained `examples/`. A fast-forward later moved your branch to `0790c94` and the files appeared. Fetching downloaded objects and updated remote-tracking references while leaving the checked-out files alone.

```mermaid
flowchart TD
    A["Fetch upstream"] --> B["Inspect upstream/main"]
    B --> C{"Does it contain the file?"}
    C -->|"No"| D["Check the path and target branch"]
    C -->|"Yes"| E{"Can my branch fast-forward?"}
    E -->|"Yes"| F["Advance the local branch"]
    E -->|"No"| G["Inspect both histories before integrating"]
```

First inspect:

```bash
git status
git fetch upstream
git ls-tree --name-only HEAD
git ls-tree --name-only upstream/main
git log --oneline HEAD..upstream/main
git log --oneline upstream/main..HEAD
```

`A..B` in **git log** means commits reachable from B that are absent from A. If both logs have entries, each side has unique work. A fast-forward can only advance a branch along existing ancestry.

**Your original clean, pre-contribution case** used this sequence. It is appropriate when the local branches can advance directly and working files are clean.

```bash
git switch main
git merge --ff-only upstream/main
git switch docs/event-bus-guide
git merge --ff-only main
```

Updating the fork’s main with `git push origin main` is optional when you intend to sync that remote branch too. You can push the contribution branch independently. `git pull` fetches and then integrates according to options and configuration. Separate fetch and inspection make unfamiliar histories easier to understand.

**After you have committed your own work**, the branches may diverge. A refusal from `--ff-only` protects you from choosing an integration strategy accidentally. First check whether an update is even needed. With a shared PR, follow project rules and coordinate before rewriting history. A normal merge preserves published commit IDs. Rebase recreates your commits on another base. Avoid force-pushing a first PR by reflex.

## Stage

### Four places your edits can live

```mermaid
flowchart TD
    W["Working tree · saved edits"] -->|"git add path"| I["Index · next commit"]
    I -->|"git commit"| H["HEAD · local snapshot"]
    H -->|"git push"| R["Branch on GitHub"]
    I -->|"git restore --staged path"| U["File edits stay on disk"]
```

Saving in VS Code writes a file to disk. Staging captures its contents at that moment. A commit records what is staged. Later edits require another `git add`. A push sends commits and updates a remote branch.

| Command | Comparison or action |
|---|---|
| `git status --short` | First column is index vs HEAD, second is working tree vs index |
| `git diff` | Working tree vs index for tracked paths |
| `git diff --cached` | Index vs HEAD. `--staged` is equivalent |
| `git diff HEAD` | Combined tracked-file changes since last commit |
| `git diff --cached --stat` | Changed paths and line counts only |
| `git diff --cached --check` | Check staged patch for configured whitespace errors and conflict markers |
| `git show --stat HEAD` | What the last commit recorded |
| `git diff upstream/main...HEAD` | Committed changes since the common ancestor, useful before a PR |

### Why your guide appeared twice

You staged an early version and edited it again. The same path appeared as a new staged file and a modified unstaged file. In short status, `AM` means added to index, then modified on disk. `??` means untracked. An untracked file can be absent from ordinary diff output even though you can see it in the editor.

```bash
git diff -- docs/event-bus.md
git add README.md docs/event-bus.md
git status
git diff --cached --check
git diff --cached --stat
git diff --cached
```

For your PR the final stat was **two files, 308 insertions**. This confirms scope. Read the patch too. `+` marks additions, `-` deletions, `@@` a region of a patch and `/dev/null` a missing side, common for new files. A line beginning `+++` in the patch header is a filename marker.

Trailing whitespace? In VS Code use **Trim Trailing Whitespace**, then save, review and stage again. Markdown can use two intentional end spaces for a hard break. Check the preview before stripping intentional formatting. A clean whitespace check usually prints nothing. It cannot validate grammar, imports or examples.

### Documentation review checklist

- [ ] Place the link in the README’s documentation list. From the root use `[Event Bus](docs/event-bus.md)`. From inside the guide use `[README](../README.md)`.
- [ ] Preview with Ctrl+Shift+V. Try the link. Separate headings, tables and fences with blank lines.
- [ ] Mark source fences as `python` and output fences as `text`. Keep examples self-contained or name the prerequisite explicitly.
- [ ] Copy the exact fenced contents into a clean process, without the fences. Verify case, order, units, blank lines and unwanted output.
- [ ] After a final code edit run the example again. A zero exit status can hide a broken callback.
- [ ] Keep practice scripts, credentials and environment directories out of the patch. Stage specific paths.

## Verify

These were the project’s checks at contribution time. Re-read the current contributor guide on future visits.

```bash
ruff check src tests
mypy src
pytest -v
python3 -c 'from bedrock_core import App; assert App().agent().ask("Hello").output'
```

| Check | What you observed | What it cannot establish |
|---|---|---|
| Ruff | All checks passed | Prose and Markdown correctness |
| Mypy | 22 source files clean | Runtime correctness of every input |
| Pytest | 64 passed in 0.12 s | Output of arbitrary Markdown blocks |
| Smoke test | No traceback | All provider integrations work |
| Four manual examples | Expected output confirmed | Every possible workflow |
| README preview | Guide opens | Hosted CI status |

`-v` means verbose. `python -c` executes the quoted Python string. The smoke test asserts that the response output is truthy. In Bash, `echo $?` immediately after a command reports its exit code. Zero normally indicates success. Running any other command first replaces that value. Keep Python optimisation off for assert-based checks.

A useful habit is to run baseline tests before changing files, then run the required checks again before each commit. If something fails on the baseline, record its exact error and compare with your branch before concluding your patch caused it.

## Publish

### Commit and push, as you already did

```bash
git commit -m "docs: add event bus guide with runnable stage logging example"
git show --stat HEAD
git push -u origin docs/event-bus-guide
```

`docs` described the change. This project requested a short description under 72 characters. `-m` supplies the commit message. The hash identifies the commit. `-u` configures tracking after a successful push, so subsequent updates on this branch usually need only `git push`. No staged or unsaved edits travel in a push.

| GitHub field | Your selection |
|---|---|
| Base | `chandraphp/bedrock-core` → `main` |
| Head | `sillyisafk/bedrock-core` → `docs/event-bus-guide` |
| Issue | `Fixes #26` in the body for default-branch closure on merge |
| Type | Documentation |
| Evidence or ADR for new symbols | N/A for this change |
| Mode | Draft, as welcomed by the maintainer |

**Base receives, head proposes.** If the comparison looks huge or empty, verify both repo names and branches. Check the Files changed tab. A PR is a conversation about a branch. Pushing a follow-up commit to that same branch updates the existing PR.

## Review

### Reading your GitHub screen

| Signal | Meaning | Your next move |
|---|---|---|
| 5 of 9 tasks | Counts Markdown checkboxes, including alternative change types | Leave unrelated boxes unchecked |
| Two workflows awaiting approval | A maintainer must allow those jobs to start | Wait for approval, avoid empty commits |
| No conflicts | Git can combine the current snapshots cleanly | Still check CI and feedback |
| Draft | Work is visible and cannot yet be merged | For this repo, wait for green CI and finish review prep |
| Red check | A particular job failed | Open its log, find the first actionable failure |
| Changes requested | Reviewer wants revisions | Reproduce, fix, retest, reply |
| Green checks | Reported jobs passed | Mark ready when satisfied and project requirements are met |
| Merged | The change was integrated | Sync local main and verify the merged files |

If a draft remains blocked on workflow approval, a single short comment explaining the local checks is reasonable. No need to repeatedly ping. “Ready for review” tells people your work is ready to evaluate. It does not merge the PR. A project may allow or require different timing.

### Responding to a review

Imagine the maintainer asks you to demonstrate that wildcard removal leaves specific subscriptions intact. Check the branch, edit the relevant example, run it, and rerun the four checks from [Verify](#verify). Only then stage and commit.

```bash
git branch --show-current
git status
git diff -- docs/event-bus.md
git add docs/event-bus.md
git diff --cached --check
git diff --cached
```

If the staged diff is right and the checks passed, an example follow-up would be:

```bash
git commit -m "docs: clarify wildcard unsubscription"
git push
```

Reply with what changed and how you checked it. For example, “I added a second publication after removing the type-specific callback. The example now prints exactly once.” Only say that if you actually made and verified the change.

## Recovery

| Situation | First safe action | Why |
|---|---|---|
| Wrong folder | `pwd` then `git rev-parse --show-toplevel` | Avoid acting on another project |
| Branch already exists | `git branch -a` then switch to the intended local name | `-c` means create |
| Remote already exists | `git remote -v` | You may already have the right URL |
| Staged wrong file | `git restore --staged -- path/to/file` | Keeps disk edits |
| Forgot one line after push | Edit, test, stage, make a follow-up commit | Preserves shared history |
| Push rejected | `git fetch origin` then inspect the graph | Remote may contain changes you lack |
| Wrong local commit or detached HEAD | Inspect `git reflog` and `git show HASH`, then create a rescue branch pointing at a verified commit | Gives reachable work a name |
| Conflict during merge | Read `git status`, inspect both sides, stage resolved paths | Never guess which version wins |
| Need to cancel an in-progress operation | For a merge use `git merge --abort`, for a rebase use `git rebase --abort` | Choose the one Git reports, preserve valuable edits first |
| Missing file after fetch | Compare `git ls-tree --name-only HEAD` and `upstream/main` | Fetch leaves working files alone |
| Hook error | Activate the right environment and run the reported tool | A hook may use your shell PATH |

**Slow down around destructive commands.** Plain `git restore path` can discard unstaged edits. `git reset --hard`, `git clean -fd` and forced pushes can lose work. Reflog can sometimes locate previous commits. Uncommitted edits may never have been recorded. Avoid sharing access tokens, private URLs or credentials in screenshots.

## Lab

Run this optional sandbox in Bash to recreate the exact “green and red” puzzle. It creates a fresh temporary directory, uses no remotes and leaves your project untouched. The sample identity applies only to the single practice commit.

```bash
(
  set -e
  lab=$(mktemp -d)
  echo "$lab"
  cd "$lab"
  git init -q -b main
  echo "Home" > README.md
  git add README.md
  git -c user.name=Practice -c user.email=practice@example.invalid commit -qm "start"
  git switch -qc docs/lab
  echo "Draft" > guide.md
  git add guide.md
  echo "Revision" >> guide.md
  git status --short
  git --no-pager diff --cached
  git --no-pager diff
  git add guide.md
  git status --short
)
```

**Answer key.** Expect `AM guide.md` first. The staged diff has Draft. The unstaged diff adds Revision. After staging again, the status shows a staged addition with no remaining working-tree change. The parentheses run the lab in a subshell so your original terminal directory stays the same.

**For the next contribution** open [the contribution guide](https://github.com/chandraphp/bedrock-core/blob/main/CONTRIBUTING.md), [Evidence Log](https://github.com/chandraphp/bedrock-core/blob/main/docs/decisions/evidence-log.md) and [repository](https://github.com/chandraphp/bedrock-core). Those links follow main, which can change. Notebook 01 covers Python and notebook 03 traces the design.
