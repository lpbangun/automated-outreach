#!/usr/bin/env python3
"""Voice checks and edit learning for outreach drafts. Standard library only; sends nothing.

lint        flag AI tells and channel limit breaks in one draft
log-edit    record what the writer drafted next to what the sender actually sent
edit-stats  measure how much the sender still edits, and which phrases they cut
exemplars   pick the sender's own least-edited (or replied) messages as few-shot examples
"""
import argparse
import collections
import datetime as dt
import difflib
import json
from pathlib import Path
import re
import sys

CHANNELS = {
    # hard limits fail; targets warn
    'linkedin_note': {'max_chars': 300, 'target_chars': (60, 200)},
    'linkedin_dm': {'max_words': 120, 'target_words': (25, 90)},
    'email': {'max_words': 125, 'target_words': (40, 110)},
    'x_dm': {'max_chars': 280, 'target_chars': (40, 240)},
    'follow_up': {'max_words': 50, 'target_words': (8, 40)},
}

# (pattern, category). Case-insensitive, matched on word boundaries where it matters.
TELLS = [
    (r"\bi hope (this|you'?re|you are|all is)\b", 'opener'),
    (r"\bi (came across|stumbled upon|was (impressed|struck|inspired) by)\b", 'opener'),
    (r"\bi (wanted to|am|'m) reach(ing)? out\b", 'opener'),
    (r"\bmy name is\b", 'opener'),
    (r"\bas an? [a-z ]{2,30}, i\b", 'opener'),
    (r"\b(resonated|caught my eye|fascinating|insightful|inspiring)\b", 'praise'),
    (r"\b(truly|genuinely|deeply|incredibly)\b", 'praise'),
    (r"\b(amazing|incredible) (work|post|team|journey)\b", 'praise'),
    (r"\b(leverag(e|ing)|delve|synerg(y|ies)|streamlin(e|ing)|empower(ing)?|elevat(e|ing)|foster(ing)?|spearhead(ed|ing)?)\b", 'corporate'),
    (r"\bunlock(ing)? (value|growth|potential)\b", 'corporate'),
    (r"\bdrive (impact|results|value)\b", 'corporate'),
    (r"\b(passionate|thrilled) (about|to)\b", 'corporate'),
    (r"\bexcited (about|to)\b", 'corporate'),
    (r"\bjourney\b", 'corporate'),
    (r"\b(quick|brief) (15|20|30)[- ]?(min|minute)", 'ask'),
    (r"\bpick your brain\b", 'ask'),
    (r"\bi'?d love to (connect|chat|learn|hear|explore)\b", 'ask'),
    (r"\bexplore (opportunities|synergies|whether)\b", 'ask'),
    (r"\b(touch base|hop on a call)\b", 'ask'),
    (r"\blooking forward to (hearing|connecting)\b", 'closer'),
    (r"\bno (worries|pressure)( if not| at all)?\b", 'closer'),
    (r"\bi (understand|know) you'?re (busy|swamped)\b", 'closer'),
    (r"\bthanks? in advance\b", 'closer'),
    (r"\bhappy to (share|chat|adapt|discuss) (more|further)?\b", 'closer'),
    (r"\bhope to connect\b", 'closer'),
    (r"\bi don'?t want to assume\b", 'hedge'),
    (r"\bif (this|that) is even\b", 'hedge'),
    (r"\bi want to be transparent\b", 'hedge'),
    (r"\bi could be wrong\b", 'hedge'),
    (r"\bsmall artifact\b", 'hedge'),
    (r"\bvalidate (whether|if)\b", 'hedge'),
    (r"\b(it'?s|this is) not (just )?(about )?[^.?!,]{1,40}, (it'?s|but)\b", 'structure'),
    (r"^\s*(quick (thought|question)|tl;?dr)\s*:", 'structure'),
]
TELLS = [(re.compile(p, re.I | re.M), c) for p, c in TELLS]
DASH = re.compile(r'[—–]| -- ')
SENTENCE = re.compile(r'[^.!?\n]+[.!?]?')
WORD = re.compile(r"[A-Za-z0-9'’]+")
URL = re.compile(r'https?://\S+')
GREETING = re.compile(r'\s*(hi|hey|hello|dear)\b[^,.!?\n]{0,40},?\s*', re.I)
SIGNOFF = re.compile(r'\n\s*(best|best regards|kind regards|regards|warm regards|cheers|sincerely|thanks|thank you)[,!.]?\s*\n', re.I)


def sentences(text):
    body = URL.sub('LINK', text)
    return [s.strip() for s in SENTENCE.findall(body) if WORD.search(s)]


def lint(text, channel):
    """Return {'fail': [...], 'warn': [...], 'stats': {...}}. Fails block sending; warns go to the writer."""
    if channel not in CHANNELS:
        raise ValueError('Unknown channel ' + channel + '; use one of ' + ', '.join(CHANNELS))
    spec, fail, warn = CHANNELS[channel], [], []
    words, chars = len(WORD.findall(text)), len(text.strip())
    sents = sentences(text)
    lengths = [len(WORD.findall(s)) for s in sents]

    for pattern, category in TELLS:
        for m in pattern.finditer(text):
            fail.append({'rule': 'ai_tell', 'category': category, 'text': m.group(0)})
    if DASH.search(text):
        fail.append({'rule': 'dash', 'text': 'em/en dash'})
    if '!' in text:
        fail.append({'rule': 'exclamation', 'text': '!'})
    if text.count('?') > 1:
        fail.append({'rule': 'questions', 'text': str(text.count('?')) + ' question marks; keep one ask'})
    if re.search(r'^\s*[-*•]\s|\*\*|^#', text, re.M):
        fail.append({'rule': 'formatting', 'text': 'bullets, bold or headers inside a message'})
    if 'max_chars' in spec and chars > spec['max_chars']:
        fail.append({'rule': 'length', 'text': f'{chars} chars > {spec["max_chars"]}'})
    if 'max_words' in spec and words > spec['max_words']:
        fail.append({'rule': 'length', 'text': f'{words} words > {spec["max_words"]}'})
    if channel != 'email' and SIGNOFF.search('\n' + text + '\n'):
        fail.append({'rule': 'signoff', 'text': 'no sign-off outside email'})

    lo, hi = spec.get('target_chars') or spec.get('target_words')
    size = chars if 'target_chars' in spec else words
    if not lo <= size <= hi:
        warn.append({'rule': 'target_length', 'text': f'{size} outside {lo}-{hi}'})
    body = [s for s in sents if not GREETING.fullmatch(s)]
    if channel != 'linkedin_note' and body and re.match(r"\s*(?:(?:hi|hey|hello|dear)\b[^,\n]*,\s*)?i\b", body[0], re.I):
        warn.append({'rule': 'opens_with_i', 'text': 'first line is about the sender; lead with them'})
    if re.search(r"\b(can we|open to|be open to) connect(ing)?\?", text, re.I):
        warn.append({'rule': 'empty_ask', 'text': 'ask to connect asks for nothing; close with a fit check'})
    i_starts = sum(1 for s in sents if re.match(r"\s*i\b", s, re.I))
    if i_starts >= 3:
        warn.append({'rule': 'i_heavy', 'text': f'{i_starts} sentences start with I'})
    if len(lengths) >= 3:
        mean = sum(lengths) / len(lengths)
        spread = (sum((n - mean) ** 2 for n in lengths) / len(lengths)) ** .5
        if mean and spread / mean < .25:
            warn.append({'rule': 'flat_rhythm', 'text': f'sentence lengths too even ({lengths}); vary them'})
        if mean > 22:
            warn.append({'rule': 'long_sentences', 'text': f'mean {mean:.0f} words per sentence'})
    if len(URL.findall(text)) > 1:
        warn.append({'rule': 'links', 'text': 'more than one link in a first touch'})
    return {'channel': channel, 'pass': not fail, 'fail': fail, 'warn': warn,
            'stats': {'words': words, 'chars': chars, 'sentences': len(sents), 'sentence_words': lengths}}


def similarity(a, b):
    return difflib.SequenceMatcher(None, a.strip(), b.strip(), autojunk=False).ratio()


def removed_phrases(draft, sent, n=3):
    """Word n-grams present in the draft and gone from the sent message: what the sender cuts."""
    def grams(text):
        w = [x.lower() for x in WORD.findall(text)]
        return collections.Counter(' '.join(w[i:i + n]) for i in range(len(w) - n + 1))
    return sorted((grams(draft) - grams(sent)).keys())


def log_edit(path, record):
    for key in ('channel', 'draft', 'sent'):
        if not record.get(key):
            raise ValueError('Edit record needs ' + key)
    if record['channel'] not in CHANNELS:
        raise ValueError('Unknown channel ' + record['channel'])
    row = {**record, 'similarity': round(similarity(record['draft'], record['sent']), 4),
           'logged_at': record.get('logged_at') or dt.datetime.now(dt.timezone.utc).isoformat()}
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a', encoding='utf-8') as f:
        f.write(json.dumps(row, ensure_ascii=False) + '\n')
    return row


def load(path):
    rows = []
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def edit_stats(rows, threshold=.9, top=15):
    out = {'records': len(rows), 'threshold': threshold, 'by_channel': {}}
    cut = collections.Counter()
    for row in rows:
        c = out['by_channel'].setdefault(row['channel'], {'n': 0, 'send_ready': 0, 'similarity_sum': 0.0, 'replied': 0, 'reply_known': 0})
        c['n'] += 1
        c['similarity_sum'] += row['similarity']
        c['send_ready'] += row['similarity'] >= threshold
        if row.get('replied') is not None:
            c['reply_known'] += 1
            c['replied'] += bool(row['replied'])
        cut.update(removed_phrases(row['draft'], row['sent']))
    for c in out['by_channel'].values():
        c['send_ready_share'] = round(c['send_ready'] / c['n'], 3)
        c['mean_similarity'] = round(c.pop('similarity_sum') / c['n'], 3)
        c['reply_rate'] = round(c['replied'] / c['reply_known'], 3) if c['reply_known'] else None
    # A phrase cut once is noise; one the sender cuts repeatedly belongs on the tell list.
    out['repeatedly_cut'] = [{'phrase': p, 'times': k} for p, k in cut.most_common(top) if k >= 2]
    return out


def exemplars(rows, channel, k=3, threshold=.9):
    """Sender-voiced examples: replied messages first, then the least-edited ones. Uses the sent text."""
    pool = [r for r in rows if r['channel'] == channel and lint(r['sent'], channel)['pass']]
    pool.sort(key=lambda r: (not r.get('replied'), -r['similarity']))
    picked = [r for r in pool if r.get('replied') or r['similarity'] >= threshold] or pool
    return [{'sent': r['sent'], 'replied': r.get('replied'), 'similarity': r['similarity']} for r in picked[:k]]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('lint'); p.add_argument('channel', choices=sorted(CHANNELS)); p.add_argument('file', help='draft text file, or - for stdin')
    p = sub.add_parser('log-edit'); p.add_argument('log'); p.add_argument('record', help='JSON with channel, draft, sent; optional replied, recipient_role, run_id')
    p = sub.add_parser('edit-stats'); p.add_argument('log'); p.add_argument('--threshold', type=float, default=.9)
    p = sub.add_parser('exemplars'); p.add_argument('log'); p.add_argument('channel', choices=sorted(CHANNELS)); p.add_argument('-k', type=int, default=3)
    args = parser.parse_args(argv)
    if args.command == 'lint':
        text = sys.stdin.read() if args.file == '-' else Path(args.file).read_text(encoding='utf-8')
        result = lint(text, args.channel)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result['pass'] else 1
    if args.command == 'log-edit':
        record = json.loads(Path(args.record).read_text(encoding='utf-8'))
        print(json.dumps(log_edit(args.log, record), indent=2, ensure_ascii=False))
    elif args.command == 'edit-stats':
        print(json.dumps(edit_stats(load(args.log), args.threshold), indent=2, ensure_ascii=False))
    elif args.command == 'exemplars':
        print(json.dumps(exemplars(load(args.log), args.channel, args.k), indent=2, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
