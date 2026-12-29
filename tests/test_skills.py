"""Static validation and installer behavior tests for agent-skills.

Uses Python's standard library only so local checkouts need no setup:
    python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ACTIVE_SKILLS = ("grill", "send-it", "wrap-up")
RETIRED_SKILLS = ("ship", "competitive-analysis")

FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")

# Generic leak patterns that must never appear inside the public skill directories.
PRIVATE_LEAK_PATTERNS = (
    re.compile(r"/Users/[A-Za-z0-9._-]+"),
    re.compile(r"/home/[A-Za-z0-9._-]+"),
    re.compile(r"\b[0-9]{1,3}(?:\.[0-9]{1,3}){3}\b"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"sk-ant-[A-Za-z0-9_-]{10,}"),
    re.compile(r"xox[abp]-[A-Za-z0-9-]{10,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"BEGIN [A-Z ]*PRIVATE KEY"),
)


def parse_frontmatter(text: str) -> dict[str, str]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        raise AssertionError("Missing YAML frontmatter block delimited by ---")
    fields: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise AssertionError(f"Malformed frontmatter line: {line!r}")
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip()
    return fields


def run_sh(script: Path, args: list[str], home: Path) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["HOME"] = str(home)
    return subprocess.run(
        ["sh", str(script), *args],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


class TestSkillMetadataAndHygiene(unittest.TestCase):
    def test_claude_md_imports_agents_md(self) -> None:
        agents = REPO_ROOT / "AGENTS.md"
        claude = REPO_ROOT / "CLAUDE.md"
        self.assertTrue(agents.is_file(), "AGENTS.md must exist")
        self.assertTrue(claude.is_file(), "CLAUDE.md must exist")
        self.assertEqual(claude.read_text(encoding="utf-8").strip(), "@AGENTS.md")

    def test_active_skills_have_required_files(self) -> None:
        for skill in ACTIVE_SKILLS:
            skill_dir = REPO_ROOT / skill
            self.assertTrue((skill_dir / "SKILL.md").is_file(), f"missing {skill}/SKILL.md")
            self.assertTrue((skill_dir / "README.md").is_file(), f"missing {skill}/README.md")
            installer = skill_dir / "scripts" / "install-skill-links.sh"
            self.assertTrue(installer.is_file(), f"missing {installer}")
            self.assertTrue(os.access(installer, os.X_OK), f"{installer} is not executable")

        self.assertFalse(
            (REPO_ROOT / "wrap-up" / "references").exists(),
            "wrap-up/references/ should be removed after retiring session logs",
        )

    def test_retired_skills_have_no_skill_md(self) -> None:
        for retired in RETIRED_SKILLS:
            self.assertTrue((REPO_ROOT / retired / "README.md").is_file())
            self.assertFalse((REPO_ROOT / retired / "SKILL.md").exists())

    def test_skill_frontmatter_valid(self) -> None:
        for skill in ACTIVE_SKILLS:
            text = (REPO_ROOT / skill / "SKILL.md").read_text(encoding="utf-8")
            fields = parse_frontmatter(text)
            self.assertEqual(fields.get("name"), skill, f"{skill}/SKILL.md name mismatch")
            self.assertTrue(fields.get("description"), f"{skill}/SKILL.md missing description")
            self.assertTrue(fields.get("compatibility"), f"{skill}/SKILL.md missing compatibility")

    def test_install_scripts_byte_identical_and_valid_sh(self) -> None:
        contents = [
            (REPO_ROOT / skill / "scripts" / "install-skill-links.sh").read_bytes()
            for skill in ACTIVE_SKILLS
        ]
        self.assertEqual(len(set(contents)), 1, "install-skill-links.sh must be byte-identical across skills")

        scripts = [REPO_ROOT / "scripts" / "install.sh"] + [
            REPO_ROOT / skill / "scripts" / "install-skill-links.sh" for skill in ACTIVE_SKILLS
        ]
        for script in scripts:
            self.assertTrue(os.access(script, os.X_OK), f"{script} is not executable")
            res = subprocess.run(["sh", "-n", str(script)], capture_output=True, text=True, check=False)
            self.assertEqual(res.returncode, 0, f"sh -n failed for {script}: {res.stderr}")

    def test_relative_markdown_links_resolve(self) -> None:
        md_files = sorted(REPO_ROOT.rglob("*.md"))
        self.assertGreater(len(md_files), 0)
        for md in md_files:
            body = FENCE_RE.sub("", md.read_text(encoding="utf-8"))
            for target in LINK_RE.findall(body):
                target = target.strip()
                if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                rel_path = target.split("#", 1)[0]
                if not rel_path:
                    continue
                resolved = (md.parent / rel_path).resolve()
                self.assertTrue(
                    resolved.exists(),
                    f"Broken relative link in {md.relative_to(REPO_ROOT)}: {target!r}",
                )

    def test_no_private_leaks_in_active_skills(self) -> None:
        for skill in ACTIVE_SKILLS:
            for path in sorted((REPO_ROOT / skill).rglob("*")):
                if not path.is_file():
                    continue
                text = path.read_text(encoding="utf-8")
                for pattern in PRIVATE_LEAK_PATTERNS:
                    match = pattern.search(text)
                    self.assertIsNone(
                        match,
                        f"Private pattern {pattern.pattern!r} matched in {path.relative_to(REPO_ROOT)}: "
                        f"{match.group(0) if match else ''!r}",
                    )

    def test_send_it_safeguards(self) -> None:
        text = (REPO_ROOT / "send-it/SKILL.md").read_text()
        self.assertNotIn("show the matching lines", text)
        self.assertIn("path, line number and credential type only", text)
        self.assertIn("scripts/scan.py", text)
        self.assertIn("both filename and content hits", text)
        self.assertIn(":(top,exclude,literal)<path>", text)
        self.assertIn("git diff --cached -- <Step 4 exclusions>", text)
        self.assertIn("git ls-remote --symref <remote> HEAD", text)
        self.assertIn("git show FETCH_HEAD:AGENTS.md", text)
        self.assertNotIn("falling back to `main`", text)

    def test_scan_reports_only_locations_from_subdirectory(self) -> None:
        scanner = REPO_ROOT / "send-it/scripts/scan.py"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sub = root / "sub"
            sub.mkdir()

            def git(*args):
                subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)

            git("init")
            marker = "sk-" + "z" * 24
            old = root / "old[1]"
            old.write_text("removed\n" + marker)
            git("add", "--", old.name)
            git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", "commit", "-m", "base")
            git("mv", old.name, "sub/new file")
            (sub / "new file").write_text("clean")
            (root / "extra").write_text("prefix " + marker + " suffix")
            result = subprocess.run(
                [sys.executable, scanner, old.name, "sub/new file", "extra"],
                cwd=sub, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0)
            self.assertFalse(result.stderr)
            self.assertTrue(sorted(result.stdout.splitlines()) == [
                "'extra':1: API key", "'old[1]':2: API key", "'sub/new file':2: API key",
            ])

    def test_pr_review_pins_and_log_citations(self) -> None:
        grill = (REPO_ROOT / "grill/SKILL.md").read_text()
        self.assertNotIn("gh pr checkout", grill)
        self.assertIn("git worktree add --detach <new-dir> <headRefOid>", grill)
        self.assertIn("git show <baseRefOid>:AGENTS.md", grill)
        self.assertIn("git show <headRefOid>:<path>", grill)
        wrap = (REPO_ROOT / "wrap-up/SKILL.md").read_text()
        self.assertIn("README and all other tracked docs", wrap)

    def test_no_retired_session_log_or_ship_drift(self) -> None:
        forbidden = (
            "references/session-management.md",
            "references/session-template.md",
            "/ship",
        )
        for skill in ACTIVE_SKILLS:
            for path in sorted((REPO_ROOT / skill).rglob("*.md")):
                text = path.read_text(encoding="utf-8")
                for needle in forbidden:
                    self.assertNotIn(
                        needle,
                        text,
                        f"Stale reference {needle!r} found in {path.relative_to(REPO_ROOT)}",
                    )


class TestInstallScriptsBehavior(unittest.TestCase):
    def test_per_skill_install_script(self) -> None:
        skill_dir = (REPO_ROOT / "grill").resolve()
        script = skill_dir / "scripts" / "install-skill-links.sh"

        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            home.mkdir()
            agents_link = home / ".agents" / "skills" / "grill"
            claude_link = home / ".claude" / "skills" / "grill"

            # 1. Dry run creates nothing.
            res = run_sh(script, ["--dry-run"], home)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("create", res.stdout)
            self.assertFalse(agents_link.exists() or agents_link.is_symlink())
            self.assertFalse(claude_link.exists() or claude_link.is_symlink())

            # 2. Apply creates both symlinks.
            res = run_sh(script, ["--yes"], home)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(agents_link.resolve(), skill_dir)
            self.assertEqual(claude_link.resolve(), skill_dir)

            # 3. Re-running reports ok (match line prefixes, not path substrings).
            res = run_sh(script, ["--yes"], home)
            self.assertEqual(res.returncode, 0, res.stderr)
            ok_lines = sum(line.startswith("ok ") for line in res.stdout.splitlines())
            self.assertEqual(ok_lines, 2, res.stdout)

            # 4. Existing symlink to another checkout.
            other = Path(tmp) / "other-checkout"
            other.mkdir()
            agents_link.unlink()
            agents_link.symlink_to(other)

            res = run_sh(script, ["--yes"], home)
            self.assertEqual(res.returncode, 1)
            self.assertIn("conflict", res.stderr)
            self.assertEqual(agents_link.resolve(), other.resolve())

            # Regression test: --dry-run --force previews repoint without modifying symlink.
            res = run_sh(script, ["--dry-run", "--force"], home)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("repoint", res.stdout)
            self.assertEqual(agents_link.resolve(), other.resolve())

            # --yes --force actually repoints.
            res = run_sh(script, ["--yes", "--force"], home)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(agents_link.resolve(), skill_dir)

            # 4b. Dangling symlink (the source-of-truth cutover case).
            dangling_target = Path(tmp) / "deleted-source" / "grill"
            agents_link.unlink()
            agents_link.symlink_to(dangling_target)

            res = run_sh(script, ["--yes"], home)
            self.assertEqual(res.returncode, 1)
            self.assertIn("conflict", res.stderr)

            res = run_sh(script, ["--dry-run", "--force"], home)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("repoint", res.stdout)
            self.assertEqual(os.readlink(agents_link), str(dangling_target))

            res = run_sh(script, ["--yes", "--force"], home)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(agents_link.resolve(), skill_dir)

            # 5. Regular file/directory is never overwritten, even with --force.
            claude_link.unlink()
            claude_link.mkdir()
            marker = claude_link / "keep.txt"
            marker.write_text("keep", encoding="utf-8")

            res = run_sh(script, ["--yes", "--force"], home)
            self.assertEqual(res.returncode, 1)
            self.assertIn("refusing to overwrite", res.stderr)
            self.assertTrue(marker.is_file())

            # 6. CLI argument validation.
            self.assertEqual(run_sh(script, [], home).returncode, 3)
            self.assertEqual(run_sh(script, ["--dry-run", "--yes"], home).returncode, 2)

    def test_root_install_script(self) -> None:
        root_script = REPO_ROOT / "scripts" / "install.sh"

        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            home.mkdir()

            # Dry run creates nothing in either harness directory.
            res = run_sh(root_script, ["--dry-run"], home)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertFalse((home / ".agents").exists())
            self.assertFalse((home / ".claude").exists())

            # Apply links all active skills and skips retired ones.
            res = run_sh(root_script, ["--yes"], home)
            self.assertEqual(res.returncode, 0, res.stderr)
            for skill in ACTIVE_SKILLS:
                self.assertEqual(
                    (home / ".agents" / "skills" / skill).resolve(),
                    (REPO_ROOT / skill).resolve(),
                )
                self.assertEqual(
                    (home / ".claude" / "skills" / skill).resolve(),
                    (REPO_ROOT / skill).resolve(),
                )
            for retired in RETIRED_SKILLS:
                self.assertFalse((home / ".agents" / "skills" / retired).exists())
                self.assertFalse((home / ".claude" / "skills" / retired).exists())

            # Dry-run --force forwards --force cleanly.
            other = Path(tmp) / "other"
            other.mkdir()
            link = home / ".agents" / "skills" / "send-it"
            link.unlink()
            link.symlink_to(other)
            res = run_sh(root_script, ["--dry-run", "--force", "send-it"], home)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("repoint", res.stdout)
            self.assertEqual(link.resolve(), other.resolve())

            # Named subset links only the requested skill.
            subset_home = Path(tmp) / "subset-home"
            subset_home.mkdir()
            res = run_sh(root_script, ["--yes", "grill"], subset_home)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue((subset_home / ".agents" / "skills" / "grill").is_symlink())
            self.assertFalse((subset_home / ".agents" / "skills" / "send-it").exists())

            # Retired skill explicitly named fails, and glob characters do not expand.
            self.assertNotEqual(run_sh(root_script, ["--yes", "ship"], subset_home).returncode, 0)
            self.assertNotEqual(run_sh(root_script, ["--yes", "*"], subset_home).returncode, 0)
            self.assertEqual(run_sh(root_script, [], subset_home).returncode, 3)
            self.assertEqual(run_sh(root_script, ["--dry-run", "--yes"], subset_home).returncode, 2)


if __name__ == "__main__":
    unittest.main()
