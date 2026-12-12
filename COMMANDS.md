# Session commands

The lines below are the ones you type. Install steps are in [STARTER.md](STARTER.md).

On Windows, use Git Bash. If `python` is not found, use `python3` for the virtualenv line only. After the toolbox is on, `python` and `pytest` work.

Run every block from the `splitbill-messy` folder, except the first one.

## 1. Your copy

```bash
gh repo fork akhilmadhumenon/splitbill-messy --clone
cd splitbill-messy
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

This worked when the start of the line shows `(.venv)` and the install finishes without an error.

Your fork address is `https://github.com/` plus your username plus `/splitbill-messy`. Keep it. You paste it later.

## 2. The dinner

```bash
source .venv/bin/activate
python -m app.demo
pytest
```

This worked when the demo prints Dev paying ₹34.00 and Rhea paying ₹33.00, and all tests pass.

## 3. A new terminal

Each new Terminal or Git Bash window starts with the toolbox off. Before `python` or `pytest` again:

```bash
cd splitbill-messy
source .venv/bin/activate
```

## 4. The rules file

Open the file for the editor you are using. Create it if it is not there yet.

- VS Code: `.github/copilot-instructions.md`
- Cursor: `.cursorrules`, or the first file in `.cursor/rules/`, or `.cursor/rules/workshop.mdc`
- Claude Code: `CLAUDE.md`

## 5. Claude Code

Skip this module if you are in VS Code or Cursor.

From `splitbill-messy`:

```bash
claude
```

Inside that session:

```text
/permissions
/clear
/compact
```

To see what changed:

```bash
git diff
```

## 6. Submit

The fork has to be public. The checker scores the default branch.

```bash
git add -A
git commit -m "Repair the settlement"
git push
```

This worked when the push finishes without an error.

Open https://baseline-production-3bfd36c9.up.railway.app and paste your fork link and the city `blr`. A new check replaces your previous score.

If that page is down, open an issue on `akhilmadhumenon/splitbill-messy` and choose **Score my fork**. Paste the same link and city.

## 7. Pull

Run this only when the screen says pull.

```bash
git fetch upstream
git merge upstream/main
```

This worked when your folder has the new change and your own edits are still there.
