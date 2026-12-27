#!/usr/bin/env python3
"""PreToolUse hook: ask before a merge or a push to a main branch, block force pushes.

Reads the hook input as JSON on stdin. Prints a decision, or nothing to let the command pass.

shortcut: recognises commands by their text, so aliases, scripts, `bash -c "..."` and `gh api` get
past it. Branch protection on the server is the upgrade if deliberate bypassing matters.
"""
import json
import os
import re
import shlex
import subprocess
import sys

PROTECTED = {"main", "master", "develop"}
OPERATORS = ";&|()`\n"
KEYWORDS = {"if", "then", "elif", "else", "while", "until", "do", "!", "{", "time"}
WRAPPERS = {"sudo", "env", "command", "exec", "nohup", "nice", "timeout", "xargs"}
GIT_VALUE_OPTIONS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env"}
PUSH_VALUE_OPTIONS = {"-o", "--push-option", "--repo", "--receive-pack", "--exec"}

HEREDOC = re.compile(r"(?<!<)<<-?\s*(['\"]?)([\w.-]+)\1([^\n]*)\n(?:.*?\n)??\s*\2[ \t]*(?=\n|\)|$)", re.S)
CURRENT_BRANCH = re.compile(
    r"\$\(\s*git (?:branch --show-current|rev-parse --abbrev-ref HEAD)\s*\)"
    r"|`git (?:branch --show-current|rev-parse --abbrev-ref HEAD)`"
)
# Group 1 is quoted text, which stays; comments and redirects go.
NOISE = re.compile(
    r"""('[^']*'|"(?:\\.|[^"\\])*"|\\.)"""
    r"""|(?<![^\s;&|()])\#[^\n]*"""
    r"""|(?:(?<!\S)\d+|&)?(?:>>|>\||>|<)(?:&[\d-]+|\s*(?:'[^']*'|"[^"]*"|[^\s;&|()<>'"]+))""",
    re.S,
)


def simple_commands(text):
    """Split shell text into simple commands, each a list of words."""
    text = HEREDOC.sub(r"\3\n", text.replace("\\\n", " "))
    text = NOISE.sub(lambda m: m[1] or " ", CURRENT_BRANCH.sub("HEAD", text))
    lexer = shlex.shlex(text, posix=True, punctuation_chars=OPERATORS)
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    words = []
    for token in lexer:
        if token and set(token) <= set(OPERATORS):
            yield words
            words = []
        else:
            words.append(token)
    yield words


def strip_prefix(words):
    """Drop keywords, VAR=value and wrappers such as sudo in front of the command."""
    while words and (words[0] in KEYWORDS or re.match(r"\w+=", words[0])):
        words = words[1:]
    if words and words[0] in WRAPPERS:
        names = [i for i, w in enumerate(words) if os.path.basename(w) in ("git", "gh")]
        words = words[names[0]:] if names else []
    return words


def split_options(words, value_options):
    """Return (options, positionals); a separate option value is dropped."""
    options, positionals = [], []
    words = iter(words)
    for word in words:
        if word.startswith("-") and word != "-":
            options.append(word)
            if word in value_options:
                next(words, None)
        else:
            positionals.append(word)
    return options, positionals


def git(cwd, *args):
    """Output of a read-only git query, or "" if it fails."""
    try:
        run = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True, timeout=3)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return run.stdout.strip() if run.returncode == 0 else ""


def check_push(args, cwd, branch):
    options, positionals = split_options(args, PUSH_VALUE_OPTIONS)
    refspecs = [r for r in positionals[1:] if r != "tag"]

    forced = any(
        (o.startswith("--force") and not o.startswith("--force-if-includes"))
        or o == "--mirror"
        or re.match(r"-[a-zA-Z]*f", o) and not o.startswith("-o")
        for o in options
    )
    if forced or any(r.startswith("+") for r in refspecs):
        return "deny", "Force pushes are blocked. Push a new commit, or let a human run it."

    if {"--all", "--branches"} & set(options):
        return "ask", "This pushes every branch, main branches included."
    if "--tags" in options and not refspecs:
        return None

    branch = branch or git(cwd, "symbolic-ref", "--short", "HEAD")
    pushed = git(cwd, "rev-parse", "--symbolic-full-name", f"{branch}@{{push}}") if branch else ""
    pushed_remote, _, pushed_branch = pushed.removeprefix("refs/remotes/").partition("/")
    remote = positionals[0] if positionals else pushed_remote or "origin"

    if refspecs:
        targets = [branch if r in ("HEAD", "@") else r.rpartition(":")[2] for r in refspecs]
    else:
        targets = [branch] + ([pushed_branch] if pushed_branch else [])
    targets = [t.removeprefix("refs/heads/") for t in targets]

    default = git(cwd, "symbolic-ref", "--short", f"refs/remotes/{remote}/HEAD")
    protected = PROTECTED | {default.removeprefix(f"{remote}/")}
    for target in targets:
        if not target or re.search(r"[$*]", target):
            return "ask", (
                "Cannot tell which branch this pushes to. "
                "Name it to avoid the question: git push <remote> <branch>."
            )
        if target in protected:
            return "ask", f"This pushes to {target}. Merging is a human's decision."
    return None


def check(text, cwd):
    """Return (decision, reason) for a shell command, or None to let it pass."""
    found = None
    branch = ""  # set once the command itself switches branch before it pushes
    for words in simple_commands(text):
        words = strip_prefix(words)
        if not words:
            continue
        name, args = os.path.basename(words[0]), words[1:]
        result = None
        if name == "cd":
            target = args[-1] if args else "~"
            cwd = os.path.join(cwd, os.path.expandvars(os.path.expanduser(target)))
            branch = ""
        elif name == "gh":
            if split_options(args, {"-R", "--repo"})[1][:2] == ["pr", "merge"]:
                result = "ask", "This merges a pull request. Merging is a human's decision."
        elif name == "git":
            where = cwd
            while args and args[0].startswith("-"):
                if args[0] == "-C" and len(args) > 1:
                    where = os.path.join(where, os.path.expandvars(os.path.expanduser(args[1])))
                args = args[2 if args[0] in GIT_VALUE_OPTIONS else 1:]
            if args[:1] == ["push"]:
                result = check_push(args[1:], where, branch if where == cwd else "")
            elif args[:1] in (["checkout"], ["switch"]) and "--" not in args:
                names = [a for a in args[1:] if not a.startswith("-")]
                creates = {"-b", "-B", "-c", "-C"} & set(args)
                # without a new branch the name may also be a file to restore
                if names and (creates or git(where, "branch", "--list", "--all", names[0], f"*/{names[0]}")):
                    branch = names[0]
        if result and result[0] == "deny":
            return result
        found = found or result
    return found


def main():
    data = json.load(sys.stdin)
    text = data.get("tool_input", {}).get("command", "")
    if not re.search(r"push|merge", text):
        return
    try:
        result = check(text, data.get("cwd") or os.getcwd())
    except Exception as error:  # a crash would let the command through unseen
        result = "ask", f"The merge hook could not read this command ({error})."
    if result:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": result[0],
            "permissionDecisionReason": result[1],
        }}))


if __name__ == "__main__":
    main()
