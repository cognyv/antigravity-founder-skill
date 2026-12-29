import json
import os
import re
import unittest
import xml.etree.ElementTree as ET

from _load import ROOT, SKILLS_DIR

SKILLS = [
    "founder-board",
    "founder-marketing",
    "founder-cfo",
    "founder-consumer",
    "founder-launch",
    "founder-pricing",
    "founder-offer",
    "founder-competitors",
    "founder-brand",
    "founder-ops",
    "founder-plan",
]

ALLOWED_PLUGIN_KEYS = {
    "name",
    "displayName",
    "version",
    "description",
    "logo",
    "suggestedPrompts",
    "author",
    "homepage",
    "repository",
    "disabled",
}

CLAUDE_REMNANTS = (
    "${CLAUDE_SKILL_DIR}",
    "$ARGUMENTS",
    "subagent_type",
    "Shift+Tab",
    "argument-hint:",
    "python3 ",
)


def frontmatter(path):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return (m.group(1) if m else ""), text


class Repo(unittest.TestCase):
    def test_eleven_skill_folders(self):
        found = sorted(
            d
            for d in os.listdir(SKILLS_DIR)
            if os.path.isfile(os.path.join(SKILLS_DIR, d, "SKILL.md"))
        )
        self.assertEqual(found, sorted(SKILLS))

    def test_frontmatter_name_and_description(self):
        for s in SKILLS:
            fm, text = frontmatter(os.path.join(SKILLS_DIR, s, "SKILL.md"))
            self.assertIn("name: %s\n" % s, fm + "\n", s)
            self.assertRegex(fm, r"description: ", s)
            self.assertNotIn("argument-hint:", fm, s)
            self.assertGreater(len(fm), 300, "%s description is too thin" % s)
            self.assertGreater(len(text.splitlines()), 60, s)

    def test_plugin_root_tool_paths_exist(self):
        for s in SKILLS:
            _, text = frontmatter(os.path.join(SKILLS_DIR, s, "SKILL.md"))
            for rel in re.findall(r"<plugin-root>/(skills/[\w.\-/]+\.(?:py|md|json))", text):
                self.assertTrue(
                    os.path.exists(os.path.normpath(os.path.join(ROOT, rel))),
                    "%s: missing %s" % (s, rel),
                )

    def test_antigravity_plugin_manifest(self):
        self.assertFalse(
            os.path.exists(os.path.join(ROOT, ".claude-plugin")),
            ".claude-plugin directory should be removed for native Antigravity plugins",
        )
        manifest_path = os.path.join(ROOT, "plugin.json")
        self.assertTrue(os.path.isfile(manifest_path), "root plugin.json missing")
        with open(manifest_path, encoding="utf-8") as fh:
            plugin = json.load(fh)
        unknown = set(plugin.keys()) - ALLOWED_PLUGIN_KEYS
        self.assertEqual(unknown, set(), f"Unsupported plugin.json keys: {unknown}")
        self.assertEqual(plugin["name"], "founder-skill")
        self.assertEqual(plugin["logo"], "assets/logo.svg")
        self.assertEqual(len(plugin.get("suggestedPrompts", [])), 3)

        logo_path = os.path.join(ROOT, plugin["logo"])
        self.assertTrue(os.path.isfile(logo_path), "assets/logo.svg missing")
        tree = ET.parse(logo_path)
        root_el = tree.getroot()
        self.assertTrue(root_el.tag.endswith("svg"))
        self.assertEqual(root_el.attrib.get("width"), "128")
        self.assertEqual(root_el.attrib.get("height"), "128")
        self.assertEqual(root_el.attrib.get("viewBox"), "0 0 128 128")

    def test_custom_agents(self):
        agents_dir = os.path.join(ROOT, "agents")
        for agent_name in ("founder-board-member", "founder-buyer"):
            path = os.path.join(agents_dir, agent_name + ".md")
            self.assertTrue(os.path.isfile(path), f"Missing agent {agent_name}")
            fm, _ = frontmatter(path)
            self.assertIn(f"name: {agent_name}", fm)
            self.assertIn("description:", fm)
            self.assertIn("tools:", fm)
            self.assertIn("subagent: true", fm)
            self.assertIn("mainAgent: false", fm)
            self.assertIn("excludeDefaultComponents: false", fm)

    def test_no_claude_code_remnants(self):
        targets = [os.path.join(SKILLS_DIR, s, "SKILL.md") for s in SKILLS]
        agents_dir = os.path.join(ROOT, "agents")
        for fname in os.listdir(agents_dir):
            if fname.endswith(".md"):
                targets.append(os.path.join(agents_dir, fname))
        for path in targets:
            with open(path, encoding="utf-8") as fh:
                content = fh.read()
            for token in CLAUDE_REMNANTS:
                self.assertNotIn(token, content, f"{os.path.relpath(path, ROOT)} contains {token!r}")

    def test_readme_contents(self):
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
            readme = fh.read()
        for required in (
            "Jake Schincariol",
            "cognyv/antigravity-founder-skill",
            "--council",
            "run_workflow",
            "## Fine print",
        ):
            self.assertIn(required, readme)
        for s in SKILLS:
            self.assertIn(f"`skills/{s}`", readme)

    def test_examples_parse(self):
        for rel in ("founder-cfo/example.json", "founder-consumer/customer.example.json"):
            with open(os.path.join(SKILLS_DIR, rel), encoding="utf-8") as fh:
                json.load(fh)


if __name__ == "__main__":
    unittest.main()
