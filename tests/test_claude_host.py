"""Claude project command entrypoints."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ResearchAutoEntrypoint(unittest.TestCase):
    def test_command_exists_and_uses_main_agent_decisions(self):
        text = (ROOT / '.claude/commands/research-auto.md').read_text()
        self.assertIn('disable-model-invocation: true', text)
        self.assertIn('references/decision-cards.md', text)
        self.assertNotIn('choose_card', text)
        self.assertIn('AWAITING_TOPIC_APPROVAL', text)
        target = ROOT / '.claude/commands' / '../skills/research-agent-team/references/decision-cards.md'
        self.assertTrue(target.resolve().exists())


class ResearchAutopilotEntrypoint(unittest.TestCase):
    def test_command_exists_and_links_resolve(self):
        cmd_dir = ROOT / '.claude/commands'
        text = (cmd_dir / 'research-autopilot.md').read_text()
        self.assertIn('disable-model-invocation: true', text)
        for marker in ('AWAITING_TOPIC_APPROVAL', 'AWAITING_RESOURCE', 'research-auto.md',
                       'references/decision-cards.md', 'SKILL.md#post-topic-autopilot'):
            self.assertIn(marker, text)
        for rel in ('research-auto.md', '../skills/research-agent-team/SKILL.md',
                    '../skills/research-agent-team/references/decision-cards.md'):
            self.assertTrue((cmd_dir / rel).resolve().exists(), rel)
        skill = (ROOT / '.claude/skills/research-agent-team/SKILL.md').read_text()
        self.assertIn('## Post-topic autopilot', skill)


class ResearchGateEntrypoint(unittest.TestCase):
    def test_command_and_modular_skill_exist_and_links_resolve(self):
        cmd_dir = ROOT / '.claude/commands'
        text = (cmd_dir / 'research-gate.md').read_text()
        self.assertIn('disable-model-invocation: true', text)
        for marker in ('research-gate/SKILL.md', 'research_gate.py', 'approve --stage topic', 'approve --stage plan'):
            self.assertIn(marker, text)
        skill_dir = ROOT / '.claude/skills/research-gate'
        skill = (skill_dir / 'SKILL.md').read_text()
        for rel in ('references/principles.md', 'references/gates.md', 'references/workflow.md',
                    'references/artifacts-and-ids.md', 'scripts/research_gate.py', 'templates/topic.md'):
            self.assertTrue((skill_dir / rel).exists(), rel)
        self.assertIn('references/gates.md', skill)


if __name__ == '__main__':
    unittest.main()
