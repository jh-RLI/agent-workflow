#!/usr/bin/env python3
"""PreToolUse hook: ask before a merge or a push to a main branch, block force pushes.

Reads the hook input as JSON on stdin. Prints a decision, or nothing to let the command pass.

shortcut: recognises commands by their text, so aliases, scripts, `bash -c "..."` and `gh api` get
past it, as does --git-dir. Branch protection on the server is the upgrade if deliberate bypassing matters.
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
WRAPPERS = {"sudo", "env", "command", "exec", "nohup", "nice", "timeout", "xargs", "setsid", "stdbuf"}
GIT_VALUE_OPTIONS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env"}
NEW_BRANCH_OPTIONS = {"-b", "-B", "-c", "-C", "--create", "--force-create", "--orphan"}
PUSH_VALUE_OPTIONS = {"-o", "--push-option", "--repo", "--receive-pack", "--exec"}

HEREDOC = re.compile(r"(?<!<)<<-?\s*\\?(['\"]?)([\w.-]+)\1([^\n]*)\n(?:.*?\n)??\s*\2[ \t]*(?=\n|\)|$)", re.S)
CURRENT_BRANCH = re.compile(
    r"\$\(\s*git (?:branch --show-current|rev-parse --abbrev-ref HEAD)\s*\)"
    r"|`git (?:branch --show-current|rev-parse --abbrev-ref HEAD)`"
)
REPO_ROOT = re.compile(r"\$\(\s*git rev-parse --show-toplevel\s*\)")
# Group 1 is quoted text; the rest is comments and redirects.
NOISE = re.compile(
    r"""(\$'(?:\\.|[^'\\])*'|'[^']*'|"(?:\\.|[^"\\])*"|\\.)"""
    r"""|(?<![^\s;&|()])\#[^\n]*"""
    r"""|(?:(?<!\S)\d+|&)?(?:>>|>\||>|<)(?:&[\d-]+|\s*(?:'[^']*'|"[^"]*"|[^\s;&|()<>'"]+))""",
    re.S,
)


def clean(match):
    """Drop comments and redirects, keep quoted text, bring "$(command)" out of its quotes."""
    quoted = match[1]
    if not quoted:
        return " "
    if quoted.startswith("$'"):
        return "_"  # shlex cannot read $'...'
    inner = re.findall(r"(?<!\\)\$\(([^()]*)", quoted) if quoted.startswith('"') else []
    return "".join(f"$({NOISE.sub(clean, i)})" for i in inner) or quoted


def simple_commands(text):
    """Split shell text into simple commands, each a list of words; "(" and ")" come on their own."""
    text = HEREDOC.sub(r"\3\n", text.replace("\\\n", " "))
    text = NOISE.sub(clean, REPO_ROOT.sub(".", CURRENT_BRANCH.sub("HEAD", text)))
    lexer = shlex.shlex(text, posix=True, punctuation_chars=OPERATORS)
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    words = []
    for token in lexer:
        if token and set(token) <= set(OPERATORS):
            yield words
            yield from ([c] for c in token if c in "()")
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


def switched_branch(args, cwd):
    """Branch that `git checkout`, `git switch` or `git branch -M` leaves checked out, or ""."""
    names = [a for a in args[1:] if a == "-" or not a.startswith("-")]
    if not names or "--" in args:
        return ""
    if args[0] == "branch":
        return names[-1] if {"-m", "-M"} & set(args) else ""
    if NEW_BRANCH_OPTIONS & set(args):
        return names[0]
    if names[0] == "-":
        return git(cwd, "rev-parse", "--abbrev-ref", "@{-1}")
    if {"-t", "--track"} & set(args):
        return names[0].partition("/")[2]
    # the name may also be a file to restore
    known = git(cwd, "branch", "--list", "--all", names[0], f"*/{names[0]}")
    return names[0] if known else ""


def check_push(args, cwd, switched_to):
    """Judge a `git push`; switched_to is the branch an earlier command checks out, or ""."""
    options, positionals = split_options(args, PUSH_VALUE_OPTIONS)
    refspecs = [r for r in positionals[1:] if r != "tag"]
    if "--help" in options:
        return None

    forced = any(
        (o.startswith("--force") and not o.startswith("--force-if-includes"))
        or o == "--mirror"
        or re.match(r"-[a-zA-Z0-9]*f", o) and not o.startswith("-o")
        for o in options
    )
    if forced or any(r.startswith("+") for r in refspecs):
        return "deny", "Force pushes are blocked. Push a new commit, or let a human run it."

    if {"--all", "--branches"} & set(options):
        return "ask", "This pushes every branch, main branches included."
    if "--tags" in options and not refspecs:
        return None

    branch = switched_to or git(cwd, "symbolic-ref", "--short", "HEAD")
    pushed = git(cwd, "rev-parse", "--symbolic-full-name", f"{branch}@{{push}}") if branch else ""
    pushed_remote, _, pushed_branch = pushed.removeprefix("refs/remotes/").partition("/")
    remote = positionals[0] if positionals else pushed_remote or "origin"

    if refspecs:
        targets = [branch if r in ("HEAD", "@") else r.rpartition(":")[2] for r in refspecs]
    else:
        targets = [branch] + ([pushed_branch] if pushed_branch else [])
    targets = [re.sub(r"^(refs/)?heads/", "", t) for t in targets]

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
    outer_folders = []  # a subshell's cd ends with the subshell
    switched = {}  # folder -> branch the command itself checks out before it pushes
    variables = dict(os.environ)

    def folder(base, path):
        return os.path.normpath(os.path.join(base, os.path.expanduser(path)))

    for words in simple_commands(text):
        if words == ["("]:
            outer_folders.append(cwd)
        elif words == [")"] and outer_folders:
            cwd = outer_folders.pop()
        words = [
            re.sub(r"\$(?:(\w+)|\{(\w+)\})", lambda m: variables.get(m[1] or m[2], m[0]), w)
            for w in words
        ]
        if words and all(re.match(r"\w+=", w) for w in words):
            variables.update(w.split("=", 1) for w in words)
        words = strip_prefix(words)
        if not words:
            continue
        name, args = os.path.basename(words[0]), words[1:]
        result = None
        if name in ("cd", "pushd"):
            cwd = folder(cwd, args[-1] if args else "~")
        elif name == "gh":
            options, positionals = split_options(args, {"-R", "--repo"})
            if positionals[:2] == ["pr", "merge"] and "--help" not in options:
                result = "ask", "This merges a pull request. Merging is a human's decision."
        elif name == "git":
            where = cwd
            while args and args[0].startswith("-"):
                if args[0] == "-C" and len(args) > 1:
                    where = folder(where, args[1])
                args = args[2 if args[0] in GIT_VALUE_OPTIONS else 1:]
            if args[:1] == ["push"]:
                result = check_push(args[1:], where, switched.get(where, ""))
            elif args and args[0] in ("checkout", "switch", "branch"):
                switched[where] = switched_branch(args, where) or switched.get(where, "")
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
