"""Offline package checks; these do not prove live Oracle or browser behavior."""

from html import unescape
import json
from pathlib import Path
import re
from textwrap import dedent
import unittest
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "workshops" / "sandbox" / "manifest.json"


def copy_blocks(markdown):
    matches = re.findall(r"(?ms)^ *<copy>[ \t]*\n(.*?)^ *</copy>[ \t]*$", markdown)
    return [dedent(block).rstrip() for block in matches]


def learner_pages():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    return [
        (entry, (MANIFEST.parent / entry["filename"]).resolve())
        for entry in manifest["tutorials"]
        if not urlsplit(entry["filename"]).scheme
    ]


def learner_labs():
    return [
        (entry, path)
        for entry, path in learner_pages()
        if entry["title"].startswith("Lab ")
    ]


class WorkshopPackageTests(unittest.TestCase):
    def test_five_participant_labs_are_numbered_from_one(self):
        labs = learner_labs()
        self.assertEqual(len(labs), 5)
        for number, (entry, path) in enumerate(labs, 1):
            with self.subTest(lab=number):
                self.assertTrue(entry["title"].startswith(f"Lab {number}: "))
                self.assertNotIn("ADMIN", entry["title"])
                self.assertEqual(unescape(path.read_text(encoding="utf-8").splitlines()[0]), "# " + entry["title"])
        self.assertTrue((MANIFEST.parent / "index.html").is_file())

    def test_task_numbers_are_contiguous_in_each_lab(self):
        for _, path in learner_labs():
            tasks = [int(number) for number in re.findall(r"^## Task (\d+):", path.read_text(encoding="utf-8"), re.M)]
            with self.subTest(file=path.name):
                self.assertTrue(tasks)
                self.assertEqual(tasks, list(range(1, len(tasks) + 1)))

    def test_learner_pages_do_not_manage_data_cache(self):
        for _, path in learner_pages():
            text = unescape(path.read_text(encoding="utf-8"))
            with self.subTest(file=path.name):
                self.assertNotRegex(text, re.compile(r"\b(?:DBMS_EXT_TABLE_CACHE|USER_EXTERNAL_TAB_CACHES|Lake\s+Cache)\b", re.I))

    def test_final_lab_combines_model_gap_build_and_answer(self):
        entry, path = learner_labs()[-1]
        text = path.read_text(encoding="utf-8")
        self.assertEqual(entry["title"], "Lab 5: Create an Analytic View with Codex")
        headings = re.findall(r"^## Task \d+: (.+)$", text, re.M)
        self.assertEqual(headings, [
            "Ask the harder business question",
            "Review the governed-model requirements",
            "Ask Codex to build the model",
            "Ask the final business question",
        ])
        self.assertIn("report their count for the same common month", text)
        self.assertFalse((ROOT / "governed-question" / "governed-question.md").exists())

    def test_local_table_contract_is_consistent_across_labs_and_runtime(self):
        sources = (ROOT / "connect-sources" / "connect-sources.md").read_text(encoding="utf-8")
        enrichment = (ROOT / "ai-enrichment" / "ai-enrichment.md").read_text(encoding="utf-8")
        runtime = (ROOT / "starter-kit" / "livelab_mcp.py").read_text(encoding="utf-8")
        boundary = (ROOT / "connect-codex" / "connect-codex.md").read_text(encoding="utf-8")
        names = (
            "lab_products_raw_t",
            "lab_digital_intent_raw_t",
            "lab_returns_raw_t",
        )
        for name in names:
            with self.subTest(table=name):
                self.assertIn(f"CREATE TABLE {name} AS", sources)
                self.assertIn(name.upper(), enrichment)
                self.assertIn(name.upper(), runtime)
        self.assertNotRegex(runtime, r"LAB_(?:PRODUCTS|DIGITAL_INTENT|RETURNS)_RAW_V")
        self.assertIn("user_tab_comments", enrichment)
        self.assertIn("user_col_comments", enrichment)
        self.assertIn("only through a suitable, validated Analytic View", " ".join(boundary.split()))
        self.assertIn("withhold the ranking", boundary)

    def test_setup_boundary_does_not_start_the_model_build(self):
        setup = (ROOT / "connect-codex" / "connect-codex.md").read_text(encoding="utf-8")
        section = setup.split("## Task 2: Establish the MCP boundary", 1)[1]
        prompt = copy_blocks(section)[0]
        acknowledgment = prompt.split("\nSETUP\n", 1)[1]
        self.assertEqual(acknowledgment.strip(), (
            "Run the silent connection check now. If it passes, reply exactly:\n"
            "Ready. What business question would you like to explore?"
        ))
        self.assertNotIn("CURRENT AUTHORIZED TASK", prompt)
        self.assertNotIn("I authorize creation", prompt)

    def test_complete_boundary_contains_the_conditional_sql_av_workflow(self):
        setup = (ROOT / "connect-codex" / "connect-codex.md").read_text(encoding="utf-8")
        setup_section = setup.split("## Task 2: Establish the MCP boundary", 1)[1]
        setup_prompt = copy_blocks(setup_section)[0]
        workflow = setup_prompt.split("6. Build the model only when I explicitly ask", 1)[1]
        workflow = " ".join(workflow.split())
        for requirement in (
            "Reuse a suitable existing AV and its dependencies",
            "Use adp_run_query for explicit SQL DDL",
            "Aggregate digital events and returned quantities independently by product and month",
            "preserving keys present in either source",
            "latest shared completed calendar month",
            "Reconcile both measures to the local sources",
            "After a timeout, inspect whether the operation completed before retrying",
        ):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, workflow)

    def test_missing_category_rule_has_an_explicit_nonblocking_default(self):
        setup = (ROOT / "connect-codex" / "connect-codex.md").read_text(encoding="utf-8")
        section = setup.split("## Task 2: Establish the MCP boundary", 1)[1]
        prompt = copy_blocks(section)[0]
        flat = " ".join(prompt.split())
        for requirement in (
            "Use the saved category rule when available",
            'put null or blank categories in "Unknown / Unspecified" in the derived model',
            "Keep their totals in reconciliation",
            "report them separately from named-category recommendations",
        ):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, flat)

    def test_boundary_is_established_only_in_lab_three(self):
        boundary_locations = []
        for _, path in learner_pages():
            for prompt in copy_blocks(path.read_text(encoding="utf-8")):
                if re.search(r"^BOUNDARY$", prompt, re.M):
                    boundary_locations.append(path.relative_to(ROOT))
        self.assertEqual(boundary_locations, [Path("connect-codex/connect-codex.md")])

    def test_final_build_prompt_is_a_short_request_not_another_boundary(self):
        final = (ROOT / "analytic-views" / "analytic-views.md").read_text(encoding="utf-8")
        build_section = final.split("## Task 3: Ask Codex to build the model", 1)[1]
        build_prompt = copy_blocks(build_section)[0]
        approved_prompt = (
            "Go ahead: create or reuse and validate one Analytic View to answer:\n"
            "Which product categories should we prioritize, balancing current customer interest with returns?\n\n"
            "Follow the established boundary. Use existing local tables and reviewed metadata. "
            "Reuse suitable dependencies and create only what is missing in PEAKGEAR_USER. "
            "Avoid repeated discovery and unnecessary rebuilds, but keep the required validation.\n\n"
            "Return a short summary of the AV and validation results."
        )
        self.assertEqual(build_prompt, approved_prompt)
        self.assertLess(len(build_prompt.split()), 120)
        self.assertNotIn("BOUNDARY", build_prompt)
        self.assertNotIn("You are the PeakGear business analyst", build_prompt)
        self.assertNotIn("adp_get_connection_info", build_prompt)
        self.assertNotIn("adp_run_query", build_prompt)
        self.assertNotIn("adp_build_analytic_view", build_prompt)
        self.assertNotIn("SETUP ACKNOWLEDGMENT", build_prompt)
        self.assertNotRegex(build_prompt, r"(?m)^\d+\. ")
        self.assertNotIn("All Stores", final)
        self.assertNotIn("store drill-down", final)

    def test_current_workshop_does_not_require_two_analytic_views(self):
        pages = [path for _, path in learner_pages()]
        pages += list((ROOT / "documentation").glob("*.md"))
        for path in pages:
            with self.subTest(file=path.name):
                self.assertNotRegex(path.read_text(encoding="utf-8"), re.compile(r"\b(?:both|two)\s+Analytic Views\b", re.I))

    def test_every_learner_code_block_has_copy_markup(self):
        fence = re.compile(r"^(?P<indent> {0,4})(?P<fence>~{3,}|`{3,})[^\n]*\n(?P<body>.*?)^(?P=indent)(?P=fence)[ \t]*$", re.M | re.S)
        for _, path in learner_pages():
            text = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.S)
            blocks = list(fence.finditer(text))
            markers = re.findall(r"^ {0,4}(?:~{3,}|`{3,})[^\n]*$", text, re.M)
            with self.subTest(file=path.name):
                self.assertEqual(len(markers), 2 * len(blocks), "Unbalanced code fences")
                for block in blocks:
                    body = block["body"].strip()
                    self.assertTrue(body.startswith("<copy>"))
                    self.assertTrue(body.endswith("</copy>"))
                    self.assertEqual(body.count("<copy>"), 1)
                    self.assertEqual(body.count("</copy>"), 1)

    def test_starter_kit_link_uses_supported_markdown_not_html(self):
        text = (ROOT / "connect-codex" / "connect-codex.md").read_text(encoding="utf-8")
        self.assertIn(
            "[**Download Here — PeakGear LiveLab Starter Kit (.zip)**](../downloads/peakgear-livelab-starter-kit.zip)",
            text,
        )
        self.assertNotRegex(text, r"<a\s+href=")

    def test_mac_and_windows_setup_are_in_the_same_kit(self):
        source = ROOT / 'starter-kit'
        for name in ('01-setup-peakgear-mcp.command', '01-setup-peakgear-mcp.ps1',
                     '02-peakgear-livelab-admin.command', '02-peakgear-livelab-admin.ps1',
                     'livelab_setup.py', 'livelab_mcp.py'):
            with self.subTest(file=name):
                self.assertTrue((source / name).is_file())
        instructions = (ROOT / 'connect-codex/connect-codex.md').read_text(encoding="utf-8")
        self.assertIn('### macOS: Terminal', instructions)
        self.assertIn('### Windows: Windows PowerShell', instructions)
        self.assertIn('step 6 of your', instructions)
        self.assertIn('Windows Credential Manager', instructions)
        self.assertIn('01-setup-peakgear-mcp.ps1', instructions)
        self.assertIn('Expand-Archive', instructions)

    def test_enrichment_keeps_the_same_question_and_uses_saved_descriptions(self):
        raw = (ROOT / "connect-codex/connect-codex.md").read_text(encoding="utf-8")
        enrichment = (ROOT / "ai-enrichment/ai-enrichment.md").read_text(encoding="utf-8")
        setup, question = raw.split("## Task 3:", 1)
        before = copy_blocks(question)[0]
        after = copy_blocks(enrichment.split("## Task 4:", 1)[1])[0]
        self.assertEqual(before, after)
        boundary = copy_blocks(setup.split("## Task 2:", 1)[1])[0]
        for view in ("USER_TAB_COMMENTS", "USER_COL_COMMENTS"):
            self.assertIn(view, boundary)
            self.assertIn(view.lower(), enrichment)
        self.assertIn("Tags are optional.", " ".join(boundary.split()))
        self.assertNotRegex(enrichment, r"(?i)\btags\b")

    def test_copied_commands_use_literal_underscores(self):
        for _, path in learner_pages():
            for block in copy_blocks(path.read_text(encoding="utf-8")):
                with self.subTest(lab=path.name):
                    self.assertNotIn(r"\_", block)

    def test_source_connection_finishes_with_both_credentials_and_add(self):
        text = (ROOT / "connect-sources/connect-sources.md").read_text(encoding="utf-8")
        task = text.split("## Task 2: Connect the Databricks Unity Catalog", 1)[1]
        task = task.split("### SQL reference", 1)[0]
        self.assertIn("**Add > Iceberg Catalog**", task)
        self.assertIn("**Test** before clicking **Add**", " ".join(task.split()))
        self.assertIn("Object storage data access was not tested", " ".join(task.split()))
        self.assertIn("Task 3's sample queries verify data access", task)
        self.assertIn("**PeakGear - Live source checks**", text)
        self.assertIn("**PeakGear - Local snapshots**", text)

    def test_local_links_resolve_and_images_have_alt_text(self):
        link = re.compile(r"(!?)\[([^\]]*)\]\(([^\s)]+)\)")
        for _, path in learner_pages():
            text = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.S)
            for image, label, destination in link.findall(text):
                with self.subTest(file=path.name, destination=destination):
                    if image:
                        self.assertTrue(label.strip(), "Image must have alternate text")
                    parsed = urlsplit(destination)
                    if not parsed.scheme and parsed.path:
                        self.assertTrue((path.parent / unquote(parsed.path)).is_file())

    def test_filenames_are_lowercase(self):
        for path in ROOT.rglob("*"):
            if "__pycache__" in path.parts or path.name == ".DS_Store":
                continue
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertEqual(path.name, path.name.lower())

    def test_starter_kit_zip_matches_all_source_files(self):
        source = ROOT / "starter-kit"
        expected = {
            path.relative_to(ROOT).as_posix()
            for path in source.rglob("*")
            if path.is_file() and "__pycache__" not in path.parts and path.name != ".DS_Store"
        }
        with ZipFile(ROOT / "downloads" / "peakgear-livelab-starter-kit.zip") as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual({name for name in archive.namelist() if not name.endswith("/")}, expected)
            for name in expected:
                with self.subTest(member=name):
                    self.assertEqual(archive.read(name), (ROOT / name).read_bytes())


if __name__ == "__main__":
    unittest.main()
