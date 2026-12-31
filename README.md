# RelayCheck

Did the files change since the previous agent ran tests?

From a Git worktree with Python 3.11+ run the following commands.
The first runs a trusted command from the repository root. The next agent runs the second.

    python relaycheck.py run python -m unittest -v
    python relaycheck.py check

MATCH (0) means the current file contents match the last successful command.
STALE (1) lists changed paths. Missing evidence (2) or errors require a fresh run.
A failed run clears previous evidence. Only paths and hashes live in the Git directory.

Prototype limits: one runner per worktree. Reads tracked and nonignored untracked
files twice. Excludes ignored outputs, permissions, environment and staged-only
differences. No submodules or symlinks. A match cannot establish coverage or
authenticate a result. Use CI for independent validation.
