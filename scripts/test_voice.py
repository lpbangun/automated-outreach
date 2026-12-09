import json
from pathlib import Path
import re
import tempfile
import unittest
import voice as v

SPEC = Path(__file__).resolve().parent.parent / 'references' / 'voice.md'

AI_DRAFT = ("Hi Priya, I hope you're doing well! I came across your recent post about scaling the support org "
            "at Ramp and found it truly insightful. As someone passionate about operations and AI, I've spent the "
            "last three years streamlining workflows and driving impact across teams. I'd love to connect and "
            "explore whether there might be an opportunity to contribute to your team's journey. Would you be open "
            "to a quick 15-minute chat next week? No pressure at all, and thanks in advance for your time. "
            "Looking forward to hearing from you!")

HUMAN_DRAFT = ("Priya, your line about support breaking at the handoff, not at the bot, is the thing nobody says out "
               "loud. I ran support ops at Acme through the same switch and our CSAT fell on escalations, not "
               "deflections.\n\nI applied for the Support Ops lead role. Is handoff design part of it?")


def spec_examples():
    """Every quoted 'After' or channel example in voice.md, paired with its channel."""
    text = SPEC.read_text(encoding='utf-8')
    blocks = re.split(r'\n\*\*(.+?)\*\*\n', text.split('## Examples', 1)[1])
    channel_of = {'LinkedIn DM': 'linkedin_dm', 'Email': 'email', 'X DM': 'x_dm', 'LinkedIn connection note': 'linkedin_note'}
    out = []
    for title, body in zip(blocks[1::2], blocks[2::2]):
        channel = next(c for k, c in channel_of.items() if title.startswith(k))
        good = body.split('After', 1)[-1]
        quoted = '\n'.join(line[2:] if line.startswith('> ') else '' for line in good.splitlines() if line.startswith('>'))
        out.append((title, channel, quoted.strip()))
    return out


class LintTests(unittest.TestCase):
    def test_typical_model_draft_fails_on_many_tells(self):
        result = v.lint(AI_DRAFT, 'linkedin_dm')
        self.assertFalse(result['pass'])
        categories = {f.get('category') for f in result['fail']}
        self.assertTrue({'opener', 'praise', 'corporate', 'ask', 'closer'} <= categories)
        self.assertIn('exclamation', {f['rule'] for f in result['fail']})

    def test_human_draft_passes(self):
        result = v.lint(HUMAN_DRAFT, 'linkedin_dm')
        self.assertTrue(result['pass'], result['fail'])

    def test_spec_examples_pass_their_own_linter(self):
        examples = spec_examples()
        self.assertEqual(len(examples), 4)
        for title, channel, text in examples:
            with self.subTest(title):
                self.assertTrue(v.lint(text, channel)['pass'], v.lint(text, channel)['fail'])

    def test_channel_hard_limits(self):
        self.assertIn('length', {f['rule'] for f in v.lint('word ' * 130, 'email')['fail']})
        self.assertIn('length', {f['rule'] for f in v.lint('a' * 290, 'x_dm')['fail']})
        with self.assertRaises(ValueError):
            v.lint('hi', 'carrier_pigeon')

    def test_dashes_questions_signoff_formatting(self):
        rules = {f['rule'] for f in v.lint('Your post — great. Why? How?\n- point\n\nBest,\nAlex', 'linkedin_dm')['fail']}
        self.assertTrue({'dash', 'questions', 'formatting', 'signoff'} <= rules)
        self.assertNotIn('signoff', {f['rule'] for f in v.lint('Short note about routing.\n\nBest,\nAlex', 'email')['fail']})

    def test_greeting_is_not_an_i_opener(self):
        email = 'Hi Sejal,\n\nYour posting calls out the onboarding handoff. I built a demo for that.\n\nLogani'
        self.assertNotIn('opens_with_i', {w['rule'] for w in v.lint(email, 'email')['warn']})
        self.assertIn('opens_with_i', {w['rule'] for w in v.lint('Hi Sam, I built a demo. Your team ships fast.', 'email')['warn']})

    def test_rhythm_and_i_warnings(self):
        flat = 'I built the tool here. I ran the team here. I wrote the docs here. I shipped the app here.'
        warns = {w['rule'] for w in v.lint(flat, 'linkedin_dm')['warn']}
        self.assertTrue({'opens_with_i', 'i_heavy', 'flat_rhythm'} <= warns)


class EditLearningTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.log = Path(self.temp.name) / 'edits.jsonl'

    def test_log_and_stats(self):
        v.log_edit(self.log, {'channel': 'linkedin_dm', 'draft': AI_DRAFT, 'sent': HUMAN_DRAFT, 'replied': True})
        v.log_edit(self.log, {'channel': 'linkedin_dm', 'draft': AI_DRAFT.replace('Priya', 'Sam'), 'sent': HUMAN_DRAFT.replace('Priya', 'Sam')})
        v.log_edit(self.log, {'channel': 'x_dm', 'draft': 'same text here', 'sent': 'same text here'})
        stats = v.edit_stats(v.load(self.log), top=200)
        self.assertEqual(stats['records'], 3)
        self.assertEqual(stats['by_channel']['x_dm']['send_ready_share'], 1.0)
        self.assertEqual(stats['by_channel']['linkedin_dm']['send_ready'], 0)
        self.assertEqual(stats['by_channel']['linkedin_dm']['reply_rate'], 1.0)
        cut = {row['phrase'] for row in stats['repeatedly_cut']}
        self.assertIn('looking forward to', cut)

    def test_log_requires_fields(self):
        with self.assertRaises(ValueError):
            v.log_edit(self.log, {'channel': 'email', 'draft': 'x'})

    def test_exemplars_prefer_replied_and_skip_failing_sends(self):
        v.log_edit(self.log, {'channel': 'linkedin_dm', 'draft': HUMAN_DRAFT, 'sent': HUMAN_DRAFT})
        v.log_edit(self.log, {'channel': 'linkedin_dm', 'draft': AI_DRAFT, 'sent': AI_DRAFT})
        v.log_edit(self.log, {'channel': 'linkedin_dm', 'draft': 'x', 'sent': 'Dana, your routing writeup was clear. I built tiering at Acme. Did mid-market break for you?', 'replied': True})
        picked = v.exemplars(v.load(self.log), 'linkedin_dm', k=3)
        self.assertTrue(picked[0]['replied'])
        self.assertNotIn(AI_DRAFT, [p['sent'] for p in picked])

    def test_cli_lint_exit_code(self):
        draft = Path(self.temp.name) / 'd.txt'
        draft.write_text(AI_DRAFT, encoding='utf-8')
        self.assertEqual(v.main(['lint', 'linkedin_dm', str(draft)]), 1)
        draft.write_text(HUMAN_DRAFT, encoding='utf-8')
        self.assertEqual(v.main(['lint', 'linkedin_dm', str(draft)]), 0)


if __name__ == '__main__':
    unittest.main()
