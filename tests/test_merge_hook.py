"""Run with: python3 -m unittest discover tests

Works in a throwaway repo with a local bare remote. The hook only reads commands; nothing is pushed
by the cases themselves.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).parent.parent / "hooks" / "merge_hook.py"
sys.path.insert(0, str(HOOK.parent))
from merge_hook import check  # noqa: E402

ASK, DENY, PASS = "ask", "deny", None


def git(cwd, *args):
    subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True)


class MergeHook(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        root = Path(cls.tmp.name)
        git(root, "init", "-q", "--bare", "-b", "trunk", "remote.git")
        # one clone per checked-out branch; "trunk" is the remote's default branch
        for branch in ("trunk", "main", "master", "develop", "feat"):
            clone = root / branch
            git(root, "clone", "-q", "remote.git", branch)
            git(clone, "config", "user.name", "test")
            git(clone, "config", "user.email", "test@example.invalid")
            if branch == "trunk":
                git(clone, "commit", "-q", "--allow-empty", "-m", "start")
                git(clone, "push", "-q", "origin", "HEAD:trunk")
            else:
                git(clone, "checkout", "-q", "-b", branch, "--no-track", "origin/trunk")
            git(clone, "remote", "set-head", "origin", "trunk")
        git(root / "feat", "branch", "main", "origin/trunk")
        git(root / "main", "branch", "feat", "origin/trunk")
        # a branch that tracks the default branch, in a clone where a bare push follows the upstream
        git(root, "clone", "-q", "remote.git", "tracks-trunk")
        git(root / "tracks-trunk", "checkout", "-q", "-b", "topic", "--track", "origin/trunk")
        git(root / "tracks-trunk", "config", "push.default", "upstream")
        cls.root = root

    def run_hook(self, command, repo="feat"):
        """Run the script as Claude Code does and return its output."""
        return subprocess.run(
            [sys.executable, str(HOOK)],
            input=json.dumps({"tool_input": {"command": command}, "cwd": str(self.root / repo)}),
            capture_output=True, text=True, check=True,
        ).stdout

    def expect(self, decision, *commands, repo="feat"):
        for command in commands:
            with self.subTest(command=command, repo=repo):
                result = check(command, str(self.root / repo))
                self.assertEqual(result and result[0], decision)

    def test_merging_a_pull_request_asks(self):
        self.expect(
            ASK,
            "gh pr merge",
            "gh pr merge 3 --squash --delete-branch",
            "gh -R o/r pr merge 3",
            "gh pr -R o/r merge 3",
            "gh pr checks 3 && gh pr merge 3",
        )

    def test_push_to_a_main_branch_asks(self):
        self.expect(
            ASK,
            "git push origin main",
            "git push origin master",
            "git push origin develop",
            "git push origin trunk",
            "git push origin HEAD:main",
            "git push origin feat:refs/heads/main",
            "git push -u origin main 2>&1 | tail -3",
            "git push origin --delete main",
            "git push origin :main",
            "git push origin feat main",
            "git push --all origin",
            "git push origin 'refs/heads/*:refs/heads/*'",
        )

    def test_bare_push_on_a_main_branch_asks(self):
        for repo in ("main", "master", "develop", "trunk", "tracks-trunk"):
            self.expect(ASK, "git push", "git push origin", "git push 2>&1", repo=repo)
        self.expect(ASK, "git push origin HEAD", "git push -u origin HEAD", repo="main")
        self.expect(ASK, "git checkout README.md && git push", repo="main")

    def test_push_from_another_folder_or_branch(self):
        self.expect(
            ASK,
            "cd ../main && git push",
            "git -C ../main push",
            "git checkout main && git merge feat && git push",
            "git switch main; git push origin HEAD",
            'cd "$UNKNOWN_FOLDER" && git push',
            'git push origin "$UNKNOWN_BRANCH"',
        )
        self.expect(PASS, "cd ../feat && git push", "git switch -c topic && git push", repo="main")

    def test_command_forms_around_a_push(self):
        self.expect(
            ASK,
            "git add . && git commit -m 'fix #12' && git push origin main",
            "git status\ngit push origin main",
            "git push \\\n  origin main",
            "GIT_TRACE=1 git push origin main",
            "timeout 60 git push origin main",
            "if git push origin main; then echo ok; fi",
            "(git push origin main)",
            "# don't wait\ngit push origin main\n# it's done",
            "git -c core.pager=cat push origin main",
            "cat <<EOF > note.md\ntext\nEOF\ngit push origin main",
        )

    def test_force_push_is_blocked(self):
        self.expect(
            DENY,
            "git push --force",
            "git push -f",
            "git push -uf origin feat",
            "git push origin feat --force",
            "git push --force-with-lease",
            "git push --force-with-lease=feat:abc123 origin feat",
            "git push origin +feat",
            "git push origin +HEAD:main",
            "git push --mirror",
            "git push origin main && git push --force origin feat",
        )

    def test_everything_else_passes(self):
        self.expect(
            PASS,
            "git push",
            "git push -u origin feat",
            "git push origin HEAD",
            'git push -u origin "$(git branch --show-current)"',
            "git push origin $(git rev-parse --abbrev-ref HEAD) 2>&1",
            "git push origin main:feat",
            "git push origin feat-main",
            "git push -o ci.skip origin feat",
            "git push --tags",
            "git push origin tag v1",
            "git merge main",
            "git fetch --force",
            "git stash push -m main",
            "gh pr view 3",
            "gh pr create --title 'Ask before gh pr merge' --body 'git push --force'",
            "git commit -m 'block git push --force'",
            "echo 'git push origin main'",
            "grep -rn 'gh pr merge' docs",
            "cat <<'EOF' > note.md\ngit push --force\ndon't\nEOF",
            "git commit -m \"$(cat <<'EOF'\ndon't git push origin main\nEOF\n)\"",
            "ls",
        )
        self.expect(PASS, "git push --tags", "git push origin main:feat", repo="main")

    def test_folder_and_branch_are_followed_through_the_command(self):
        self.expect(
            ASK,
            "git switch main && git switch feat && git switch - && git push",
            "git checkout --track origin/trunk && git push",
            "git -C ../main switch feat; git -C ../feat checkout main && git -C ../feat push",
            "pushd ../main && git push",
            "git branch -M main && git push",
            "B=main; git push origin $B",
        )
        self.expect(
            ASK,
            "(cd ../feat && git status) && git push",
            "X=$(cd ../feat && pwd); git push",
            'cd "$(git rev-parse --show-toplevel)" && git push',
            repo="main",
        )
        self.expect(
            PASS,
            'cd "$(git rev-parse --show-toplevel)" && git push',
            "BRANCH=$(git branch --show-current) && git push -u origin $BRANCH",
            'BRANCH="$(git branch --show-current)"; git push -u origin "${BRANCH}"',
            f"D={self.root}/feat; cd $D && git push",
        )
        self.expect(
            PASS,
            "git switch --create fix && git push -u origin HEAD",
            "git checkout --orphan fix && git push -u origin HEAD",
            repo="main",
        )

    def test_command_inside_double_quotes(self):
        self.expect(
            ASK,
            'echo "$(git push origin main 2>&1)"',
            'RESULT="$(gh pr merge 3 --squash 2>&1)"',
        )
        self.expect(DENY, 'echo "done: $(git push --force)"')
        self.expect(
            PASS,
            'git commit -m "don\'t merge $(date)" && git push',
            "echo 'literal $(git push --force)'",
        )

    def test_rarer_spellings(self):
        self.expect(ASK, "git push origin feat:heads/main", "setsid git push origin main")
        self.expect(DENY, "git push -4f origin feat")
        self.expect(
            PASS,
            "git commit -m $'don\\'t merge'",
            "cat > f <<\\EOF\ngit push --force\nEOF",
            "gh pr merge --help",
            "git push --help",
        )

    def test_script_output(self):
        for command, decision in (
            ("git push origin main", ASK),
            ("git push --force", DENY),
            ("git push origin 'main", ASK),  # unreadable: the quote never closes
        ):
            with self.subTest(command=command):
                output = json.loads(self.run_hook(command))["hookSpecificOutput"]
                self.assertEqual(output["hookEventName"], "PreToolUse")
                self.assertEqual(output["permissionDecision"], decision)
                self.assertTrue(output["permissionDecisionReason"])
        self.assertEqual(self.run_hook("git push origin feat"), "")


if __name__ == "__main__":
    unittest.main()
