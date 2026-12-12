from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml


def symlinks_supported() -> bool:
    with tempfile.TemporaryDirectory() as probe:
        try:
            (Path(probe) / "link").symlink_to("target")
        except OSError:
            return False
    return True


NEEDS_SYMLINKS = unittest.skipUnless(symlinks_supported(), "creating symlinks needs Windows Developer Mode or admin rights")


ROOT = Path(__file__).resolve().parents[2]
CORE = ROOT / "skills" / "matt-lqy-core"
LEGACY = {
    "design-an-interface-lqy", "qa-lqy", "request-refactor-plan-lqy",
    "ubiquitous-language-lqy", "edit-article-lqy", "obsidian-vault-lqy",
    "writing-great-skills-lqy",
}


def frontmatter(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8").split("---", 2)[1])


class SkillContractTests(unittest.TestCase):
    """Check installation artifacts and metadata, not model compliance with prose."""

    def test_original_personal_skills_remain_available(self) -> None:
        names = {p.parent.name for p in (ROOT / "skills").glob("*/*/SKILL.md")}
        self.assertTrue(LEGACY <= names)
        self.assertTrue({"clean", "simple", "ralph-plan-lqy", "handoff-out", "gitnexus", "mermaid-gate-lqy", "mole"} <= names)
        self.assertFalse({"implement-spec-lqy", "setup-ts-deep-modules-lqy"} & names)
        self.assertNotIn("resolving-merge-conflicts-lqy", names)

    def test_factory_and_chief_are_separate_explicit_installable_skills(self) -> None:
        base = ROOT / "skills/matt-lqy-in-progress"
        marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        listed = {name for plugin in marketplace["plugins"] for name in plugin["skills"]}
        for name in ("software-factory-lqy", "chief-of-staff-lqy"):
            with self.subTest(skill=name):
                path = base / name
                self.assertTrue((path / "SKILL.md").is_file(), f"missing {name}")
                self.assertIn(f"./skills/matt-lqy-in-progress/{name}", listed)
                self.assertTrue(frontmatter(path / "SKILL.md")["disable-model-invocation"])
                metadata = yaml.safe_load((path / "agents/openai.yaml").read_text(encoding="utf-8"))
                self.assertFalse(metadata["policy"]["allow_implicit_invocation"])
        factory = base / "software-factory-lqy"
        source = ROOT / "upstream/mattpocock/skills/in-progress/software-factory"
        baseline = ROOT / "baselines/matt-zh/matt-zh-in-progress/software-factory-zh"
        for path in source.glob("*.md"):
            if path.name in {"SKILL.md", "UPSTREAM_MATTOCOCK.md"}:
                continue
            with self.subTest(support=path.name):
                self.assertEqual((factory / path.name).read_bytes(), (baseline / path.name).read_bytes())

    def test_new_skills_have_matching_harness_invocation_policy(self) -> None:
        for name, explicit_only in (("pr-lqy", False), ("retro-lqy", True), ("writing-for-agents-lqy", False)):
            with self.subTest(skill=name):
                path = CORE / name
                skill = frontmatter(path / "SKILL.md")
                metadata = yaml.safe_load((path / "agents" / "openai.yaml").read_text(encoding="utf-8"))
                self.assertEqual(skill.get("disable-model-invocation", False), explicit_only)
                self.assertEqual(metadata.get("policy", {}).get("allow_implicit_invocation", True), not explicit_only)

    def test_ralph_and_implement_invocation_metadata(self) -> None:
        ralph = ROOT / "skills" / "lqy-local" / "ralph-plan-lqy"
        self.assertTrue(frontmatter(ralph / "SKILL.md")["disable-model-invocation"])
        self.assertFalse(frontmatter(CORE / "implement-lqy" / "SKILL.md").get("disable-model-invocation", False))

    def test_subagent_entry_invocation_metadata(self) -> None:
        path = CORE / "implement-spec-subagent-lqy"
        self.assertTrue((path / "SKILL.md").is_file(), "missing optional subagent implementation entry")
        self.assertTrue(frontmatter(path / "SKILL.md")["disable-model-invocation"])
        metadata = yaml.safe_load((path / "agents/openai.yaml").read_text(encoding="utf-8"))
        self.assertFalse(metadata["policy"]["allow_implicit_invocation"])

    def test_subagent_entry_ships_on_demand_shared_worktree_rules(self) -> None:
        path = CORE / "implement-spec-subagent-lqy"
        self.assertIn("](SHARED-WORKTREE.md)", (path / "SKILL.md").read_text(encoding="utf-8"))
        self.assertTrue((path / "SHARED-WORKTREE.md").is_file())

    def test_github_tracker_documents_preserve_machine_commands(self) -> None:
        # Cloud containers reject `gh issue`/`gh repo`; the shipped skill doc uses `gh api` only.
        text = (CORE / "setup-matt-pocock-skills-lqy/issue-tracker-github.md").read_text(encoding="utf-8")
        self.assertNotIn("gh issue ", text)
        self.assertNotIn("gh repo ", text)
        self.assertIn('gh api repos/{owner}/{repo}/issues/<number>/comments -f body="..."', text)
        self.assertIn("gh api --method PATCH repos/{owner}/{repo}/issues/<number> -f state=closed", text)
        self.assertIn("gh api repos/{owner}/{repo} --jq .full_name", text)
        self.assertIn("dependencies/blocked_by", text)
        self.assertIn("issue_dependencies_summary.blocked_by", text)
        self.assertIn("## Blocked by", text)
        self.assertIn("## Git", text)
        for path in (ROOT / "docs/agents/issue-tracker.md",):
            with self.subTest(path=str(path)):
                text = path.read_text(encoding="utf-8")
                self.assertNotIn('gh issue close <number> --comment', text)
                self.assertIn('gh issue comment <number> --body', text)
                self.assertIn('gh issue close <number>', text)
                self.assertIn('gh repo view --json nameWithOwner', text)
                self.assertIn('gh issue edit <child> --add-blocked-by <blocker>', text)
                self.assertIn('issue_dependencies_summary.blocked_by', text)
                self.assertIn('select(.state == "OPEN")', text)
                self.assertIn('## Blocked by', text)
                self.assertIn('## Git', text)

    def test_claude_code_reviewer_is_read_only_without_a_turn_limit(self) -> None:
        reviewer = frontmatter(CORE / "setup-matt-pocock-skills-lqy/templates/claude-code-reviewer.md")
        self.assertEqual("lqy-reviewer", reviewer["name"])
        self.assertNotIn("maxTurns", reviewer)
        tools = {tool.strip() for tool in reviewer["tools"].split(",")}
        denied = {tool.strip() for tool in reviewer["disallowedTools"].split(",")}
        self.assertFalse({"Agent", "Edit", "Write"} & tools)
        self.assertTrue({"Agent", "Edit", "Write", "mcp__gitnexus__*"} <= denied)

    def test_feature_gate_payload_matches_project_copy(self) -> None:
        setup = CORE / "setup-matt-pocock-skills-lqy"
        self.assertTrue((setup / "scripts/feature_docs.py").is_file())
        self.assertTrue((setup / "templates/feature.md").is_file())
        self.assertEqual((setup / "feature-docs.md").read_bytes(),
                         (ROOT / "docs/agents/feature-docs.md").read_bytes())

    def test_installed_skill_sync_keeps_feature_data_and_carries_portable_tool(self) -> None:
        with tempfile.TemporaryDirectory(prefix="project sync ") as directory:
            project = Path(directory)
            installed = project / ".agents/skills/setup-matt-pocock-skills-lqy"
            installed.mkdir(parents=True)
            (installed / "SKILL.md").write_text(
                "---\nname: setup-matt-pocock-skills-lqy\ndescription: old installed version\n---\n")
            record = project / "docs/features/existing.md"
            record.parent.mkdir(parents=True)
            record.write_text("项目自有事实，不应随 skills 升级覆盖。\n")
            before = record.read_bytes()
            policy = project / "docs/agents/feature-docs.md"
            policy.parent.mkdir(parents=True)
            policy.write_text("# Feature 记录\n\n## 当前启用状态\n未启用。\n")
            policy_before = policy.read_bytes()
            result = subprocess.run([sys.executable, str(ROOT / "scripts/sync_installed_project_skills.py"),
                                     str(project)], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(policy.read_bytes(), policy_before)
            self.assertFalse((project / ".feature-docs").exists())
            tool = installed / "scripts/feature_docs.py"
            self.assertEqual(tool.read_bytes(), (CORE / "setup-matt-pocock-skills-lqy/scripts/feature_docs.py").read_bytes())
            result = subprocess.run(["git", "-C", str(project), "init", "-b", "main"], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(result.returncode, 0, result.stderr)
            result = subprocess.run([sys.executable, str(tool), "--repo", str(project), "install", "--scope", "lib/**"],
                                    capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue((project / ".feature-docs/tool.py").is_file())
            self.assertEqual(record.read_bytes(), before)

    @NEEDS_SYMLINKS
    def test_installed_skill_sync_leaves_symlinked_installs_alone(self) -> None:
        with tempfile.TemporaryDirectory(prefix="project sync ") as directory:
            project = Path(directory)
            skills = project / ".agents/skills"
            target = project / "checkout/arch-check"
            target.mkdir(parents=True)
            (target / "SKILL.md").write_text("---\nname: arch-check\ndescription: linked checkout\n---\n")
            (skills).mkdir(parents=True)
            (skills / "arch-check").symlink_to(target)
            copied = skills / "simple"
            copied.mkdir()
            (copied / "SKILL.md").write_text("---\nname: simple\ndescription: old installed version\n---\n")
            result = subprocess.run([sys.executable, str(ROOT / "scripts/sync_installed_project_skills.py"),
                                     "--source", str(ROOT), str(project)], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("arch-check (symlink to", result.stdout)
            self.assertTrue((skills / "arch-check").is_symlink())
            self.assertIn("linked checkout", (target / "SKILL.md").read_text(encoding="utf-8"))
            self.assertEqual((copied / "SKILL.md").read_bytes(),
                             next(ROOT.glob("skills/*/simple/SKILL.md")).read_bytes())
            self.assertEqual([], list(skills.glob(".*.sync-tmp")))

    def test_glossary_is_the_single_root_source(self) -> None:
        self.assertTrue((ROOT / "GLOSSARY.md").is_file())
        self.assertFalse((ROOT / "CONTEXT.md").exists())


class BaselineTranslationContractTests(unittest.TestCase):
    def test_baseline_preserves_source_invocation_contract(self) -> None:
        for profile in sorted((ROOT / "baselines" / "matt-zh").glob("*/*/LOCALIZATION.md")):
            match = re.search(r"Upstream path: `([^`]+)`", profile.read_text(encoding="utf-8"))
            self.assertIsNotNone(match, str(profile))
            source = frontmatter(ROOT / match.group(1) / "SKILL.md")
            translated = frontmatter(profile.parent / "SKILL.md")
            with self.subTest(skill=profile.parent.name):
                self.assertEqual(translated.get("disable-model-invocation", False), source.get("disable-model-invocation", False))
                if "argument-hint" in source:
                    self.assertIsInstance(translated.get("argument-hint"), str)
                    self.assertTrue(translated["argument-hint"].strip())

    def test_tracker_baseline_contains_updated_machine_commands(self) -> None:
        setup = ROOT / "baselines/matt-zh/matt-zh-core/setup-matt-pocock-skills-zh"
        github = (setup / "issue-tracker-github.md").read_text(encoding="utf-8")
        self.assertIn("gh issue view <number> --json number,title,body,labels,comments", github)
        self.assertIn("gh issue create --parent <parent>", github)
        self.assertIn("gh issue edit <parent> --add-sub-issue <child>", github)
        self.assertIn("gh api --paginate", github)
        for command in ("gh issue edit <child> --add-blocked-by <blocker>",
                        'select(.state == "OPEN")', "gh repo view --json nameWithOwner"):
            self.assertIn(command, github)
        self.assertNotIn('gh issue close <number> --comment', github)
        gitlab = (setup / "issue-tracker-gitlab.md").read_text(encoding="utf-8")
        self.assertIn("glab issue list -O json", gitlab)
        self.assertIn("projects/:id/issues/<child-iid>/links", gitlab)
        self.assertIn("glab mr list -O json", gitlab)
        self.assertIn("glab issue create --linked-issues <map> --link-type relates_to", gitlab)
        self.assertIn("glab api projects/:id/issues/<map>/links", gitlab)
        local = (setup / "issue-tracker-local.md").read_text(encoding="utf-8")
        self.assertIn(".scratch/<feature-slug>/spec.md", local)
        self.assertNotIn(".scratch/<feature-slug>/PRD.md", local)

    def test_report_template_preserves_upstream_code_and_css_tokens(self) -> None:
        source = (ROOT / "upstream/mattpocock/skills/engineering/improve-codebase-architecture/HTML-REPORT.md").read_text(encoding="utf-8")
        code_blocks = re.findall(r"```[^\n]*\n(.*?)```", source, re.DOTALL)
        for path in (
            ROOT / "baselines/matt-zh/matt-zh-core/improve-codebase-architecture-zh/HTML-REPORT.md",
            CORE / "improve-codebase-architecture-lqy/HTML-REPORT.md",
        ):
            with self.subTest(path=str(path)):
                translated = path.read_text(encoding="utf-8")
                self.assertEqual(re.findall(r"```[^\n]*\n(.*?)```", translated, re.DOTALL), code_blocks)
                self.assertIn("text-xs uppercase tracking-wider", translated)
                self.assertNotIn("track-wider", translated)


class RepositoryCheckCliTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)
        for name in ("skills", "upstream", "baselines", ".claude-plugin"):
            shutil.copytree(ROOT / name, self.repo / name, ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
        (self.repo / "scripts").mkdir()
        shutil.copy2(ROOT / "scripts" / "check_matt_zh_skills.py", self.repo / "scripts")
        for name in ("README.md", "GLOSSARY.md", "CONTEXT.md"):
            if (ROOT / name).exists():
                shutil.copy2(ROOT / name, self.repo / name)

    def check(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(self.repo / "scripts" / "check_matt_zh_skills.py")], text=True, encoding="utf-8", capture_output=True, cwd=self.repo)

    def test_accepts_current_repository_without_a_user_system_validator(self) -> None:
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_rejects_conflicting_pi_and_codex_invocation_policies(self) -> None:
        metadata = self.repo / "skills" / "matt-lqy-core" / "retro-lqy" / "agents" / "openai.yaml"
        data = yaml.safe_load(metadata.read_text(encoding="utf-8"))
        data["policy"]["allow_implicit_invocation"] = True
        metadata.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
        result = self.check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invocation policy", result.stderr)

    def test_rejects_nontext_when_to_use_metadata(self) -> None:
        skill = self.repo / "skills" / "matt-lqy-core" / "pr-lqy" / "SKILL.md"
        skill.write_text("---\nname: pr-lqy\ndescription: valid\nwhen_to_use: []\n---\nBody\n", encoding="utf-8")
        result = self.check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("when_to_use must be a non-empty string", result.stderr)

    def test_rejects_invalid_yaml_frontmatter(self) -> None:
        skill = self.repo / "skills" / "matt-lqy-core" / "pr-lqy" / "SKILL.md"
        skill.write_text("---\nname: pr-lqy\ndescription: broken: yaml\n---\nBody\n", encoding="utf-8")
        result = self.check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("frontmatter", result.stderr)

    def test_rejects_noninstallable_layers_in_marketplace(self) -> None:
        marketplace = self.repo / ".claude-plugin" / "marketplace.json"
        data = json.loads(marketplace.read_text(encoding="utf-8"))
        data["plugins"][0]["skills"].append("./upstream/mattpocock/skills/engineering/pr")
        marketplace.write_text(json.dumps(data), encoding="utf-8")
        result = self.check()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("non-installable", result.stderr)


if __name__ == "__main__":
    unittest.main()
