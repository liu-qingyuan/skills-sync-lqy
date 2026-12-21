"""Public CLI and real-Git contracts; no private implementation imports."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


def symlinks_supported() -> bool:
    with tempfile.TemporaryDirectory() as probe:
        try:
            (Path(probe) / "link").symlink_to("target")
        except OSError:
            return False
    return True


NEEDS_SYMLINKS = unittest.skipUnless(symlinks_supported(), "creating symlinks needs Windows Developer Mode or admin rights")


TOOL = Path(__file__).resolve().parents[1] / 'scripts/feature_docs.py'
# The gate launcher is a /bin/sh script; Windows runs it with Git for Windows' sh.
GATE = [shutil.which('sh') or 'sh'] if os.name == 'nt' else []


def run(args, cwd, **kwargs):
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1', PYTHONDONTWRITEBYTECODE='1')
    return subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", timeout=60, **kwargs)


def record(repo, slug='export', code=None, tests=None):
    meta = {'paths': (code or ['lib/export.js']) + (tests or ['qa/export.spec.js']), 'fingerprint': ''}
    path = repo / 'docs/features' / f'{slug}.md'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('---\n' + json.dumps(meta, ensure_ascii=False, indent=2) + '\n---\n'
                    '\n# Example capability\n\n## Current behavior\nReturns the agreed export result.\n\n## Limitations and remaining work\nLocal contract example.\n', encoding='utf-8', newline='\n')
    return path


class FeatureDocsContract(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='feature install ')
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name) / 'project with spaces'
        self.repo.mkdir()
        self.git('init', '-b', 'main')
        self.git('config', 'user.name', 'Contract Test')
        self.git('config', 'user.email', 'contract@example.invalid')
        (self.repo / 'lib').mkdir()
        (self.repo / 'lib/export.js').write_text('export const value = 1;\n', encoding='utf-8', newline='\n')
        (self.repo / 'qa').mkdir()
        (self.repo / 'qa/export.spec.js').write_text('// existing project test entry\n', encoding='utf-8', newline='\n')
        self.doc = record(self.repo)

    def git(self, *args, ok=True):
        result = run(['git', *args], self.repo)
        if ok:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def cli(self, *args, repo=None, tool=TOOL):
        return run([sys.executable, str(tool), '--repo', str(repo or self.repo), *args], TOOL.parent)

    def success(self, *args, **kwargs):
        result = self.cli(*args, **kwargs)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def install(self):
        self.success('install', '--scope', 'lib/**')
        self.success('review', 'export', '--confirm')

    def baseline(self):
        self.install()
        self.git('add', '.')
        self.git('commit', '-m', 'baseline')

    def test_two_fields_keep_the_index_and_bind_both_source_and_tests(self):
        meta = {'paths': ['lib/export.js', 'qa/export.spec.js'], 'fingerprint': ''}
        body = self.doc.read_text(encoding="utf-8").split('\n---\n', 1)[1]
        self.doc.write_text('---\n' + json.dumps(meta) + '\n---\n' + body, encoding='utf-8', newline='\n')
        self.install()
        self.assertIn('export\tExample capability\tfresh\tdocs/features/export.md', self.success('list').stdout)
        saved = json.loads(self.doc.read_text(encoding="utf-8").split('---', 2)[1])
        self.assertEqual(set(saved), {'paths', 'fingerprint'})
        for name in meta['paths']:
            with self.subTest(path=name):
                path = self.repo / name
                path.write_text(path.read_text(encoding="utf-8") + '// changed\n', encoding='utf-8', newline='\n')
                self.assertIn('STALE export', self.cli('check').stderr)
                self.success('review', 'export', '--confirm')
                self.success('check')

    def test_first_capability_can_enable_gate_without_setup_or_authorization_marker(self):
        # Skills orchestrate default activation; the CLI does not schedule it.
        for name in ('lib', 'qa', 'docs'):
            shutil.rmtree(self.repo / name)
        self.git('commit', '--allow-empty', '-m', 'empty repository without setup or activation marker')
        self.assertFalse((self.repo / '.feature-docs').exists())
        self.assertFalse((self.repo / 'docs/features').exists())
        self.assertEqual(self.git('config', '--get', 'core.hooksPath', ok=False).returncode, 1)

        (self.repo / 'lib').mkdir()
        (self.repo / 'lib/export.py').write_text('def value():\n    return 1\n', encoding='utf-8', newline='\n')
        (self.repo / 'qa').mkdir()
        test = self.repo / 'qa/test_export.py'
        test.write_text(
            'import unittest\nfrom lib.export import value\n\n'
            'class ExportTest(unittest.TestCase):\n'
            '    def test_value(self):\n        self.assertEqual(value(), 2)\n', encoding='utf-8', newline='\n')
        failed = run([sys.executable, '-m', 'unittest', 'discover', '-s', 'qa'], self.repo)
        self.assertNotEqual(failed.returncode, 0)
        self.assertFalse((self.repo / 'docs/agents/feature-docs.md').exists())
        self.assertFalse((self.repo / '.feature-docs').exists())
        self.assertFalse((self.repo / 'docs/features').exists())
        test.write_text(test.read_text(encoding="utf-8").replace('value(), 2', 'value(), 1'), encoding='utf-8', newline='\n')
        tested = run([sys.executable, '-m', 'unittest', 'discover', '-s', 'qa'], self.repo)
        self.assertEqual(tested.returncode, 0, tested.stdout + tested.stderr)
        self.assertIn('Ran 1 test', tested.stderr)
        self.assertFalse((self.repo / '.feature-docs').exists())

        policy = self.repo / 'docs/agents/feature-docs.md'
        policy.parent.mkdir(parents=True)
        policy.write_bytes((TOOL.parent.parent / 'feature-docs.md').read_bytes())
        record(self.repo, code=['lib/export.py'], tests=['qa/test_export.py'])
        self.success('install', '--scope', 'lib/**', '--scope', 'qa/**')
        self.success('review', 'export', '--confirm')
        self.assertIn('export\tExample capability\tfresh', self.success('list').stdout)
        self.success('check')
        self.assertEqual(self.git('config', '--get', 'core.hooksPath').stdout.strip(), '.feature-docs/hooks')
        self.git('add', '.')
        self.success('check', '--staged')
        self.git('commit', '-m', 'first tested capability enables the gate in its delivery')
        self.success('check', '--ref', 'HEAD')

    def test_legacy_baseline_remains_valid_without_automatic_record_migration(self):
        # Public baseline captured from the previous five-field CLI for these fixture files.
        baseline = 'sha256:c02cae4e2c02ddbdc1a4d273bb9f535f1ebd589004ed8a0d02990c269e5ab006'
        meta = {'title': 'Existing capability', 'status': 'partial', 'code': ['lib/export.js'],
                'tests': ['qa/export.spec.js'], 'reviewed_code': baseline}
        body = self.doc.read_text(encoding="utf-8").split('\n---\n', 1)[1].replace('\n# Example capability\n', '')
        self.doc.write_text('---\n' + json.dumps(meta, ensure_ascii=False, indent=2) + '\n---\n' + body, encoding='utf-8', newline='\n')
        before = self.doc.read_bytes()
        self.success('install', '--scope', 'lib/**')
        self.success('check')
        self.assertIn('export\tExisting capability\tfresh', self.success('list').stdout)
        self.assertEqual(self.doc.read_bytes(), before)
        self.git('add', '.')
        self.git('commit', '-m', 'existing five-field record')
        self.success('check', '--ref', 'HEAD')
        self.success('review', 'export', '--confirm')
        self.assertEqual(self.doc.read_bytes(), before)

    def test_three_field_records_keep_their_fingerprint_and_are_not_rewritten(self):
        # Public baseline captured from the previous three-field CLI.
        baseline = 'sha256:a21fa6a5426df8068f61299054ff374302d6fbc89fb584de3d00993ad2a74ad4'
        meta = {'status': 'partial', 'paths': ['lib/export.js', 'qa/export.spec.js'], 'reviewed_code': baseline}
        body = self.doc.read_text(encoding="utf-8").split('\n---\n', 1)[1]
        self.doc.write_text('---\n' + json.dumps(meta, indent=2) + '\n---\n' + body, encoding='utf-8', newline='\n')
        before = self.doc.read_bytes()
        self.success('install', '--scope', 'lib/**')
        self.success('check')
        self.assertIn('export\tExample capability\tfresh', self.success('list').stdout)
        self.success('review', 'export', '--confirm')
        self.assertEqual(self.doc.read_bytes(), before)
        self.git('add', '.')
        self.git('commit', '-m', 'existing three-field record')
        self.success('check', '--ref', 'HEAD')

    def test_review_of_one_feature_is_not_blocked_by_another_unfinished_page(self):
        self.baseline()
        unfinished = self.repo / 'docs/features/second.md'
        unfinished.write_text('---\n{"paths": [', encoding='utf-8', newline='\n')
        original = unfinished.read_bytes()
        source = self.repo / 'lib/export.js'
        source.write_text(source.read_text(encoding="utf-8") + '// first worker change\n', encoding='utf-8', newline='\n')
        self.success('review', 'export', '--confirm')
        self.assertEqual(unfinished.read_bytes(), original)
        self.assertIn('INVALID_FRONT_MATTER docs/features/second.md', self.cli('check').stderr)
        self.git('add', 'lib/export.js', 'docs/features/export.md')
        self.success('check', '--staged')
        self.git('commit', '-m', 'integrator delivers only the complete feature')
        self.success('check', '--ref', 'HEAD')
        self.assertEqual(unfinished.read_bytes(), original)

    def second_feature(self):
        (self.repo / 'lib/second.js').write_text('export const value = 2;\n', encoding='utf-8', newline='\n')
        (self.repo / 'qa/second.spec.js').write_text('// second feature test entry\n', encoding='utf-8', newline='\n')
        doc = record(self.repo, 'second', code=['lib/second.js'], tests=['qa/second.spec.js'])
        self.success('review', 'second', '--confirm')
        self.git('add', 'lib/second.js', 'qa/second.spec.js', 'docs/features/second.md')
        self.git('commit', '-m', 'second independent feature')
        return doc

    def test_parallel_reviews_of_independent_features_preserve_both_workers_facts(self):
        self.baseline()
        second = self.second_feature()
        for doc, text in ((self.doc, 'first worker fact'), (second, 'second worker fact')):
            doc.write_text(doc.read_text(encoding="utf-8").replace('Returns the agreed export result.', text), encoding='utf-8', newline='\n')
        for name in ('lib/export.js', 'qa/export.spec.js', 'lib/second.js', 'qa/second.spec.js'):
            path = self.repo / name
            path.write_text(path.read_text(encoding="utf-8") + '// owned worker change\n', encoding='utf-8', newline='\n')
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda feature: self.cli('review', feature, '--confirm'), ('export', 'second')))
        for result in results:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('first worker fact', self.doc.read_text(encoding="utf-8"))
        self.assertIn('second worker fact', second.read_text(encoding="utf-8"))
        self.success('check')
        self.git('add', 'lib', 'qa', 'docs/features')
        self.success('check', '--staged')
        self.git('commit', '-m', 'single integrator delivers both features')
        self.success('check', '--ref', 'HEAD')

    def test_single_integrator_can_deliver_one_feature_while_another_is_unstaged(self):
        self.baseline()
        self.second_feature()
        second = self.repo / 'lib/second.js'
        second.write_text(second.read_text(encoding="utf-8") + '// second worker is still editing\n', encoding='utf-8', newline='\n')
        pending = second.read_bytes()
        first = self.repo / 'lib/export.js'
        first.write_text(first.read_text(encoding="utf-8") + '// first worker is complete\n', encoding='utf-8', newline='\n')
        self.success('review', 'export', '--confirm')
        self.assertIn('STALE second', self.cli('check').stderr)
        self.git('add', 'lib/export.js', 'docs/features/export.md')
        self.success('check', '--staged')
        self.git('commit', '-m', 'integrator delivers first feature only')
        self.success('check', '--ref', 'HEAD')
        changed = self.git('diff-tree', '--no-commit-id', '--name-only', '-r', 'HEAD').stdout.splitlines()
        self.assertEqual(set(changed), {'lib/export.js', 'docs/features/export.md'})
        self.assertEqual(second.read_bytes(), pending)
        self.assertIn('STALE second', self.cli('check').stderr)

    def test_install_is_idempotent_and_preserves_project_records(self):
        before = self.doc.read_bytes()
        self.success('install', '--scope', 'lib/**')
        self.assertEqual(self.doc.read_bytes(), before)
        config = json.loads((self.repo / '.feature-docs/config.json').read_text(encoding="utf-8"))
        self.assertEqual(config['managed'], ['lib/**'])
        self.assertEqual(self.git('config', '--get', 'core.hooksPath').stdout.strip(), '.feature-docs/hooks')
        self.success('review', 'export', '--confirm')
        before = self.doc.read_bytes()
        self.success('install')
        self.assertEqual(self.doc.read_bytes(), before)
        result = run([*GATE, str(self.repo / '.feature-docs/run'), 'check'], self.repo)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('not a test result', result.stdout)

    def test_check_is_read_only_and_review_requires_confirmation(self):
        self.success('install', '--scope', 'lib/**')
        before = self.doc.read_bytes()
        self.assertEqual(self.cli('check').returncode, 1)
        self.assertEqual(self.doc.read_bytes(), before)
        self.assertNotEqual(self.cli('review', 'export').returncode, 0)
        self.assertEqual(self.doc.read_bytes(), before)
        self.success('review', 'export', '--confirm')
        self.success('check')

    def test_source_and_test_changes_both_expire_the_baseline(self):
        self.install()
        for name in ('lib/export.js', 'qa/export.spec.js'):
            with self.subTest(path=name):
                path = self.repo / name
                path.write_text(path.read_text(encoding="utf-8") + '// changed\n', encoding='utf-8', newline='\n')
                result = self.cli('check')
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn('STALE export', result.stderr)
                self.success('review', 'export', '--confirm')
                self.success('check')

    def test_new_source_requires_an_owner_but_other_scopes_are_explicitly_unmanaged(self):
        self.install()
        (self.repo / 'unmanaged.js').write_text('not inside declared scope\n', encoding='utf-8', newline='\n')
        self.success('check')
        (self.repo / 'lib/new.js').write_text('export const fresh = 1;\n', encoding='utf-8', newline='\n')
        result = self.cli('check')
        self.assertEqual(result.returncode, 1)
        self.assertIn('UNOWNED lib/new.js', result.stderr)
        record(self.repo, 'second', code=['lib/new.js'])
        self.success('review', 'second', '--confirm')
        self.success('check')

    def test_index_does_not_borrow_an_unstaged_document(self):
        self.baseline()
        (self.repo / 'lib/export.js').write_text('export const value = 2;\n', encoding='utf-8', newline='\n')
        self.git('add', 'lib/export.js')
        self.success('review', 'export', '--staged', '--confirm')
        self.success('check')
        result = self.cli('check', '--staged')
        self.assertEqual(result.returncode, 1)
        self.assertIn('STALE export', result.stderr)
        refused = self.git('commit', '-m', 'missing staged record', ok=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn('STALE export', refused.stderr)
        self.git('add', 'docs/features/export.md')
        self.success('check', '--staged')
        self.git('commit', '-m', 'code and current facts together')

    def test_staged_review_binds_index_code_and_preserves_current_body(self):
        self.baseline()
        code = self.repo / 'lib/export.js'
        code.write_text('export const value = 2;\n', encoding='utf-8', newline='\n')
        self.git('add', 'lib/export.js')
        code.write_text('export const value = 3;\n', encoding='utf-8', newline='\n')
        self.doc.write_text(self.doc.read_text(encoding="utf-8") + '\nCurrent body addition, must not be lost.\n', encoding='utf-8', newline='\n')
        self.success('review', 'export', '--staged', '--confirm')
        self.assertIn('Current body addition', self.doc.read_text(encoding="utf-8"))
        self.git('add', 'docs/features/export.md')
        self.success('check', '--staged')
        self.assertEqual(self.cli('check').returncode, 1)

    def test_ref_and_real_push_do_not_borrow_working_tree_repairs(self):
        self.baseline()
        remote = Path(self.tmp.name) / 'remote.git'
        result = run(['git', 'init', '--bare', str(remote)], self.repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.git('remote', 'add', 'origin', str(remote))
        self.git('push', '-u', 'origin', 'main')
        (self.repo / 'lib/export.js').write_text('export const value = 2;\n', encoding='utf-8', newline='\n')
        self.git('add', 'lib/export.js')
        self.git('commit', '--no-verify', '-m', 'simulate bypass or interrupted record')
        self.success('review', 'export', '--confirm')
        self.success('check')
        result = self.cli('check', '--ref', 'HEAD')
        self.assertEqual(result.returncode, 1)
        self.assertIn('STALE export', result.stderr)
        refused = self.git('push', ok=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn('STALE export', refused.stderr)
        self.git('add', 'docs/features/export.md')
        self.git('commit', '-m', 'restore record agreement')
        self.git('push')
        result = run(['git', '-C', str(remote), 'config', 'receive.denyDeleteCurrent', 'ignore'], self.repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.git('push', 'origin', ':main')  # Zero local oid must skip checking deleted refs.

    def test_clone_can_restore_hooks_without_a_global_skill_installation(self):
        self.baseline()
        clone = Path(self.tmp.name) / 'clean clone'
        result = run(['git', 'clone', str(self.repo), str(clone)], self.repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotEqual(run(['git', 'config', '--get', 'core.hooksPath'], clone).returncode, 0)
        result = run([*GATE, str(clone / '.feature-docs/run'), 'install'], clone)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        (clone / 'lib/export.js').write_text('export const value = 9;\n', encoding='utf-8', newline='\n')
        result = run([*GATE, str(clone / '.feature-docs/run'), 'check'], clone)
        self.assertEqual(result.returncode, 1)
        self.assertIn('STALE export', result.stderr)

    def test_staged_review_handles_line_conversion_and_gate_assets_keep_lf(self):
        self.git('config', 'core.autocrlf', 'true')
        code = self.repo / 'lib/export.js'
        code.write_bytes(code.read_bytes().replace(b'\n', b'\r\n'))
        self.install()
        self.git('add', '.')
        # Worktree review reads files as Git stores them, so the CRLF checkout already matches the index.
        self.success('check', '--staged')
        self.success('review', 'export', '--staged', '--confirm')
        self.git('add', 'docs/features/export.md')
        self.success('check', '--staged')
        self.git('commit', '-m', 'bind the actual normalized index')
        before = self.doc.read_bytes()
        shutil.rmtree(self.repo / '.feature-docs')
        self.git('checkout', '--', '.feature-docs')
        self.success('install')
        self.assertEqual(self.doc.read_bytes(), before)
        result = run([*GATE, str(self.repo / '.feature-docs/run'), 'check', '--ref', 'HEAD'], self.repo)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_linked_worktree_uses_its_own_code_and_record(self):
        self.baseline()
        linked = Path(self.tmp.name) / 'linked worktree'
        self.git('worktree', 'add', '-b', 'linked', str(linked))
        (linked / 'lib/export.js').write_text('export const value = 8;\n', encoding='utf-8', newline='\n')
        result = run([*GATE, str(linked / '.feature-docs/run'), 'check'], linked)
        self.assertEqual(result.returncode, 1)
        self.assertIn('STALE export', result.stderr)
        self.success('check')

    def test_feature_and_source_can_be_renamed_or_removed_together(self):
        self.baseline()
        (self.repo / 'lib/export.js').rename(self.repo / 'lib/renamed.js')
        self.doc.unlink()
        record(self.repo, 'renamed', code=['lib/renamed.js'])
        self.success('review', 'renamed', '--confirm')
        self.success('check')
        self.git('add', '-A')
        self.git('commit', '-m', 'rename feature and source')
        (self.repo / 'lib/renamed.js').unlink()
        (self.repo / 'docs/features/renamed.md').unlink()
        self.success('check')
        self.git('add', '-A')
        self.git('commit', '-m', 'remove feature and source')

    def test_removing_a_record_without_removing_source_is_rejected(self):
        self.install()
        self.doc.unlink()
        result = self.cli('check')
        self.assertEqual(result.returncode, 1)
        self.assertIn('UNOWNED lib/export.js', result.stderr)

    def test_missing_references_and_malformed_records_are_rejected(self):
        self.install()
        original = self.doc.read_text(encoding="utf-8")
        fingerprint = json.loads(original.split('---', 2)[1])['fingerprint']
        variants = [original.replace('lib/export.js', 'lib/missing.js'),
                    original.replace('"fingerprint": "' + fingerprint + '"', '"fingerprint": null'),
                    original.replace('"paths": [', '"paths": [], "paths": ['),
                    original.replace('"paths": [', '"status": "implemented", "paths": ['),
                    original.replace('# Example capability\n', '# \n'),
                    original.replace('## Current behavior\nReturns the agreed export result.', '## Current behavior\n'),
                    original.replace('lib/export.js', '../outside.js')]
        for text in variants:
            with self.subTest(text=text):
                self.doc.write_text(text, encoding='utf-8', newline='\n')
                self.assertEqual(self.cli('check').returncode, 1)
        self.doc.write_text(original, encoding='utf-8', newline='\n')
        self.success('check')

    @unittest.skipIf(os.name == "nt", "Windows filesystems do not record the executable bit")
    def test_source_mode_is_part_of_the_fingerprint(self):
        self.install()
        (self.repo / 'lib/export.js').chmod(0o755)
        self.assertEqual(self.cli('check').returncode, 1)

    @NEEDS_SYMLINKS
    def test_symlinks_and_gitlinks_outside_scope_do_not_block(self):
        self.baseline()
        (self.repo / 'external-link').symlink_to('absent external path')
        self.git('add', 'external-link')
        oid = self.git('rev-parse', 'HEAD').stdout.strip()
        self.git('update-index', '--add', '--cacheinfo', f'160000,{oid},external-module')
        (self.repo / 'external-module').mkdir()
        self.success('check')
        self.success('check', '--staged')
        self.git('commit', '-m', 'unrelated link and gitlink')
        self.success('check', '--ref', 'HEAD')

    @NEEDS_SYMLINKS
    def test_managed_symlink_and_linked_ancestor_are_rejected_without_following(self):
        self.baseline()
        (self.repo / 'lib/linked.js').symlink_to('../qa/export.spec.js')
        self.assertIn('UNSUPPORTED_FILE lib/linked.js', self.cli('check').stderr)
        (self.repo / 'lib/linked.js').unlink()
        outside = Path(self.tmp.name) / 'outside source'
        shutil.move(str(self.repo / 'lib'), outside)
        (self.repo / 'lib').symlink_to(outside, target_is_directory=True)
        self.assertIn('UNSUPPORTED_FILE lib/export.js', self.cli('check').stderr)
        self.success('check', '--staged')

    def test_a_project_pre_commit_runs_after_the_record_check_without_touching_the_gate(self):
        self.baseline()
        project = self.repo / '.githooks/pre-commit'
        project.parent.mkdir()
        project.write_text('#!/bin/sh\necho "project check failed" >&2\nexit 1\n', encoding='utf-8', newline='\n')
        project.chmod(0o755)
        (self.repo / 'notes.txt').write_text('unmanaged\n', encoding='utf-8', newline='\n')
        self.git('add', '.')
        self.git('add', '--chmod=+x', '.githooks/pre-commit')
        refused = self.git('commit', '-m', 'blocked by the project check', ok=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn('project check failed', refused.stderr)
        project.write_text('#!/bin/sh\nexit 0\n', encoding='utf-8', newline='\n')
        self.git('add', '.githooks/pre-commit')
        self.git('commit', '-m', 'project check passes')
        self.success('check', '--ref', 'HEAD')

    def test_custom_hooks_are_not_overwritten_or_partially_installed(self):
        hook = self.repo / '.git/hooks/pre-commit'
        hook.write_text('#!/bin/sh\nexit 0\n', encoding='utf-8', newline='\n')
        before = hook.read_bytes()
        result = self.cli('install', '--scope', 'lib/**')
        self.assertEqual(result.returncode, 1)
        self.assertIn('HOOK_CONFLICT', result.stderr)
        self.assertEqual(hook.read_bytes(), before)
        self.assertFalse((self.repo / '.feature-docs').exists())
        hook.unlink()
        self.git('config', 'core.hooksPath', 'existing-hooks')
        result = self.cli('install', '--scope', 'lib/**')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(self.git('config', '--get', 'core.hooksPath').stdout.strip(), 'existing-hooks')

    def test_upgrade_preserves_scope_facts_and_refuses_modified_owned_assets(self):
        self.install()
        before = self.doc.read_bytes()
        self.success('install', '--scope', 'other/**')
        config = json.loads((self.repo / '.feature-docs/config.json').read_text(encoding="utf-8"))
        self.assertEqual(config['managed'], ['lib/**', 'other/**'])
        copy = Path(self.tmp.name) / 'new distribution.py'
        copy.write_bytes(TOOL.read_bytes() + b'\n# harmless newer distribution\n')
        self.success('install', tool=copy)
        self.assertEqual(self.doc.read_bytes(), before)
        self.success('check')
        owned = self.repo / '.feature-docs/hooks/pre-commit'
        owned.write_text(owned.read_text(encoding="utf-8") + '# local customization\n', encoding='utf-8', newline='\n')
        modified = owned.read_bytes()
        result = self.cli('install', tool=copy)
        self.assertEqual(result.returncode, 1)
        self.assertIn('ASSET_CONFLICT', result.stderr)
        self.assertEqual(owned.read_bytes(), modified)

    def test_missing_indexed_config_is_not_reinitialized_with_a_smaller_scope(self):
        self.install()
        self.git('add', '.feature-docs/config.json')
        config = self.repo / '.feature-docs/config.json'
        config.unlink()
        before = self.doc.read_bytes()
        result = self.cli('install', '--scope', 'other/**')
        self.assertEqual(result.returncode, 1)
        self.assertIn('MISSING_CONFIG', result.stderr)
        self.assertFalse(config.exists())
        self.assertEqual(self.doc.read_bytes(), before)

    def test_staged_config_deletion_does_not_turn_an_existing_project_into_a_fresh_install(self):
        self.baseline()
        config = self.repo / '.feature-docs/config.json'
        config.unlink()
        self.git('add', '.feature-docs/config.json')
        result = self.cli('install', '--scope', 'other/**')
        self.assertEqual(result.returncode, 1)
        self.assertIn('MISSING_CONFIG', result.stderr)
        self.assertFalse(config.exists())

    @NEEDS_SYMLINKS
    def test_dangling_config_link_is_not_replaced(self):
        control = self.repo / '.feature-docs'
        control.mkdir()
        config = control / 'config.json'
        config.symlink_to(Path(self.tmp.name) / 'nonexistent configuration')
        result = self.cli('install', '--scope', 'lib/**')
        self.assertEqual(result.returncode, 1)
        self.assertTrue(config.is_symlink())
        self.assertFalse((control / 'run').exists())

    def test_ignored_config_is_rejected_before_writing_any_assets(self):
        (self.repo / '.gitignore').write_text('*.json\n', encoding='utf-8', newline='\n')
        result = self.cli('install', '--scope', 'lib/**')
        self.assertEqual(result.returncode, 1)
        self.assertIn('IGNORED_ASSET', result.stderr)
        self.assertFalse((self.repo / '.feature-docs/run').exists())

    @NEEDS_SYMLINKS
    def test_linked_feature_directory_is_not_accepted_or_changed(self):
        outside = Path(self.tmp.name) / 'project-owned external records'
        shutil.move(str(self.repo / 'docs/features'), outside)
        (self.repo / 'docs/features').symlink_to(outside, target_is_directory=True)
        before = (outside / 'export.md').read_bytes()
        result = self.cli('install', '--scope', 'lib/**')
        self.assertEqual(result.returncode, 1)
        self.assertEqual((outside / 'export.md').read_bytes(), before)
        self.assertFalse((self.repo / '.feature-docs/run').exists())


if __name__ == '__main__':
    unittest.main()
