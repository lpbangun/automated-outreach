# Voice spec for outreach drafts

The writer reads this file and the voice brief, nothing else. The research packet, holds and citations stay with the coordinator. A writer that reads compliance text writes compliance prose.

The target is a message the sender would send without editing. Measure it with `scripts/voice.py edit-stats`: the share of drafts sent with at least 90% character similarity to what the writer produced.

## What the recipient does

They read it on a phone in about five seconds. They decide from the first line whether a person wrote it to them. If the first line could have been sent to anyone else, they stop. Everything below follows from that.

## Shape (all channels)

1. **Line 1 is about them, with a reaction.** Name the specific thing (a post, a launch, a talk, a hire) and say what you actually think about it. A reaction is an opinion, a disagreement, a consequence, or a question it raised. Restating their post back to them is not a reaction.
2. **Line 2 is the one fact about the sender that makes line 1 relevant.** State it flatly, with a number or a named thing. One fact, not a career summary.
3. **Line 3 is a small ask they can answer in one line.** Ask for interest or an opinion, not a calendar slot. Gong's analysis of 304,174 emails found interest-based asks did best on cold first touches, while specific-time asks did best later in a deal.
4. Stop. No closing pleasantry, no restating the ask, no "no worries if not".

Lead with them, not with "I". The sender's role or purpose can come in line 2.

## Channel limits

| Channel | Hard limit | Target | Notes |
|---|---|---|---|
| LinkedIn connection note | 200 chars (free), 300 (Premium) | 140–300 chars | After an application, opening with the role applied for is fine. Close with a fit check ("Is this the profile you're looking for?"), not "Can we connect?". |
| LinkedIn DM or InMail | 120 words | 40–90 words | Two or three short paragraphs. |
| Email | 125 words body | 50–110 words, 3–5 sentences | Subject 1–4 words, lowercase, no colon, no "opportunity". |
| X DM | 280 chars | 1–3 sentences | Read as a reply to something they posted. Casual register. |
| Follow-up (any) | half the first message | 1–2 sentences | Add one new thing. Never "just bumping this". |

## Register

- Write the way the sender would text a smart acquaintance they respect. Contractions, plain words, one idea per sentence.
- Vary sentence length. A four-word sentence next to a fifteen-word one is normal for people and rare in model output.
- One number beats three adjectives. "Cut onboarding from 9 days to 4" beats "significantly improved onboarding".
- At most one question mark per message.
- No exclamation marks in a first touch.
- No em dashes or en dashes. Use a period or a comma.
- No bullet lists, bold or headers inside a message.
- Sign-off for email is the first name alone. No sign-off on LinkedIn or X.

## AI tells to avoid

`scripts/voice.py lint` checks these. Each one is common in model output and rare in messages people send to each other.

**Openers:** I hope this finds you well / I hope you're doing well / I came across your / I stumbled upon / I was impressed by / I was struck by / I noticed that / I recently read / As a [title], I / My name is / I wanted to reach out / I'm reaching out because.

**Praise words:** resonated / caught my eye / fascinating / insightful / inspiring / truly / genuinely / deeply / incredible / amazing / impressive work.

**Corporate verbs:** leverage / delve / align / synergy / streamline / empower / elevate / foster / navigate / unlock / spearhead / drive impact / passionate about / excited about / thrilled.

**Asks:** Would you be open to a quick 15-minute call / I'd love to pick your brain / I'd love to connect / Let me know if you'd be open to / explore opportunities / touch base / hop on a call.

**Closers:** Looking forward to hearing from you / No worries if not / No pressure / I understand you're busy / Thanks in advance / Happy to share more / Hope to connect soon.

**Hedges this pipeline produces:** I don't want to assume / if this is even a challenge for your team / I want to be transparent / I could be wrong, but / small artifact / validate whether / happy to adapt.

**Structures:** "It's not X, it's Y" / three-item lists of adjectives or benefits / a colon headline ("Quick thought: ...") / every sentence the same length / opening three or more sentences with "I" / summarizing the recipient's own post back to them / ending with a question and then a sign-off that repeats it.

## Using the hook

Research finds the hook. The writer's job is to have a take on it.

- Weak: "I saw your post about moving support to an AI-first model. It was really insightful."
- Strong: "Your point that AI-first support fails at the handoff, not the bot, matches what I saw running ops at Acme. Our CSAT dropped on escalations, not deflections."

The weak version proves the sender read something. The strong one proves they thought about it, and gives the recipient something to reply to.

If the hook is older than 90 days, say so plainly ("your talk last spring") or pick another one. Don't pretend it is fresh.

## Job-search specifics

- Name proof as the kind of thing it is, in the sender's own vocabulary, not as a hedge. If the sender calls a project "generative UI learning modules", don't downgrade it to "a prototype" or "a demo". Keep a short approved list of how each piece of sender work is named, and use those names verbatim. Never upgrade past what that list says.
- Close with a question the recipient can answer about fit, such as whether this is the profile they're hiring for. "Can we connect?" and "Open to connecting?" ask for nothing and get edited out.

- Say what you want in plain words by line 2 or 3. People read vagueness as a hidden ask. "I applied for the PM role" or "I'm looking at PM roles on your team" is fine.
- Don't offer a deliverable ("I put together a short analysis of your onboarding") in a first touch unless it already exists and links in one click. Offers of future work read as homework for the recipient.
- Hiring managers and peers respond to evidence of the work, not to enthusiasm about the company. Cut every sentence about how excited the sender is.
- Recruiters (HR/Talent) reply more than any other function on LinkedIn: 10.9% versus 7.0% for C-level in Belkins/Expandi's 2025 data. For a recruiter, give the role and the one-line fit, and skip the clever hook.

## Examples

These pairs are illustrative and were written for this spec. Replace them with the sender's own sent messages once `voice.py exemplars` has at least three per channel. Their own messages are the best few-shot examples there are.

**LinkedIn DM, hiring manager**

Before (typical model draft, 96 words):
> Hi Priya, I hope you're doing well! I came across your recent post about scaling the support org at Ramp and found it truly insightful. As someone passionate about operations and AI, I've spent the last three years streamlining workflows and driving impact across teams. I'd love to connect and explore whether there might be an opportunity to contribute to your team's journey. Would you be open to a quick 15-minute chat next week? No pressure at all, and thanks in advance for your time. Looking forward to hearing from you!

After (52 words):
> Priya, your line about support breaking at the handoff, not at the bot, is the thing nobody says out loud. I ran support ops at Acme through the same switch and our CSAT fell on escalations, not deflections.
>
> I applied for the Support Ops lead role. Is handoff design part of it?

**Email, peer at target company**

Subject: `escalation routing`

> Hi Sam,
>
> Your team's writeup on routing escalations by account tier was the clearest version of this I've read. We tried tiering at Acme and it broke for mid-market accounts that churned fast, so I'm curious whether you hit that.
>
> I'm applying for the ops analyst role on your team. Worth a short reply on whether that problem lands with this role?
>
> Alex

**X DM**

> your thread on eval drift matched what I saw shipping a classifier last year. we only caught it because support tickets spiked. did you end up alerting on input distribution or on outputs?

**LinkedIn connection note (181 chars)**

> Hi Dana, your take that most onboarding checklists measure completion instead of time-to-first-win is right. I built ours at Acme around that. Would like to follow your work.
