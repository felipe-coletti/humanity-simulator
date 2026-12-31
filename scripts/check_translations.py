'''
Fails when only one side of a translated file pair changed.

Usage: python3 scripts/check_translations.py BASE HEAD [DEFAULT_BRANCH]

Compares the files changed between BASE and HEAD against the pairs listed
in scripts/translation_pairs.txt. A commit whose title (first line)
contains "[skip translation]" anywhere in the range skips the check. Only
titles count, so a commit body can mention the token without skipping.
'''

import subprocess
import sys
from pathlib import Path


PAIRS_FILE = Path(__file__).resolve().parent / "translation_pairs.txt"
SKIP_TOKEN = "[skip translation]"
NULL_SHA = "0" * 40


def git(*args):
    '''
    Runs git with the arguments and returns what it prints.
    '''
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def read_pairs():
    '''
    The translated file pairs listed in translation_pairs.txt.
    '''
    pairs = []

    for line in PAIRS_FILE.read_text().splitlines():
        line = line.strip()

        if not line or line.startswith("#"):
            continue

        pairs.append(tuple(line.split()))

    return pairs


def commit_exists(sha):
    '''
    Whether the commit is in the history.
    '''
    try:
        git("cat-file", "-e", f"{sha}^{{commit}}")
    except subprocess.CalledProcessError:
        return False

    return True


def resolve_base(base, head, default_branch):
    '''
    The commit to compare the head against.
    '''
    # A push that creates a branch has no "before" commit, and after a
    # force push the "before" commit is no longer in the history: compare
    # against the default branch instead, or just the last commit as a
    # fallback.
    if base and base != NULL_SHA and commit_exists(base):
        return base

    try:
        return git("merge-base", f"origin/{default_branch}", head).strip()
    except subprocess.CalledProcessError:
        return f"{head}~1"


def main():
    '''
    Fails when one side of a pair changed and the other did not.
    '''
    base, head = sys.argv[1], sys.argv[2]
    default_branch = sys.argv[3] if len(sys.argv) > 3 else "main"

    base = resolve_base(base, head, default_branch)

    changed = set(git("diff", "--name-only", base, head).split())
    titles = git("log", "--format=%s", f"{base}..{head}")

    if SKIP_TOKEN in titles:
        print(f"Found {SKIP_TOKEN!r} in a commit title: check skipped.")
        return 0

    failures = 0

    for pair in read_pairs():
        updated = [path for path in pair if path in changed]

        if updated and len(updated) < len(pair):
            missing = [path for path in pair if path not in changed]

            for path in missing:
                # GitHub Actions annotation, shown on the run and the PR.
                print(
                    f"::error file={path}::{', '.join(updated)} changed "
                    f"but {path} did not. Update the translation, or add "
                    f"{SKIP_TOKEN} to a commit title if it is not needed."
                )

            failures += 1

    if failures:
        return 1

    print("Translated files are in sync.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
