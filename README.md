# Automated Outreach

A Codex skill for finding relevant professional contacts and preparing researched, tailored outreach. It includes work-email verification, LinkedIn/X research, dedicated drafting and independent critique. **It prepares drafts; it does not send them.**

## Flow

```mermaid
flowchart TD
    A[Coordinator: brief and sender evidence] --> B[Treg discovery + Jev relevance ranking]
    B --> C[Email bot: Luna max]
    B --> D[X research bot: Luna max]
    C --> E[Coordinator: reconcile and freeze evidence]
    D --> E
    E --> V[Voice brief: hook, sender fact, ask, own past sends]
    V --> F[Dedicated writer: Sol medium, 3 variants + lint]
    F --> G[Coordinator: fact check only]
    G --> H[Independent critique: Astra low]
    H --> I{Material issue?}
    I -- Yes --> J[Targeted research or rewrite]
    J --> G
    I -- No --> K[Final report + unsent draft]
    K --> L[Sender edits and sends]
    L --> M[log-edit: draft vs sent]
    M --> V
```

Open with the recipient and a real reaction to something they did, connect one supported fact about the sender, and make one ask they can answer in a line. The [voice spec](references/voice.md) sets channel lengths and lists the AI tells that `scripts/voice.py lint` rejects. Every draft the sender edits before sending can be logged with `voice.py log-edit`; the share sent nearly unchanged is the skill's quality metric, and the sender's own sent messages become the writer's examples.

## Install and use

Clone this repository into your Codex skills directory, in a folder named `automated-outreach`, then start a new session.

```text
Use $automated-outreach to research two relevant contacts at Example Company
for a partnership introduction. Use my supplied profile, include work email
and X research, and prepare drafts without sending. Provider budget: $1 total,
with $0.50 each for Treg and OpenRouter.
```

The multi-agent flow uses the preferred models above when available and authorized; otherwise it discloses its execution limits. Live research needs Treg access; Jev ranking needs an OpenRouter key. Python 3.10+ on Linux/macOS or WSL runs the bundled CLI with no third-party packages. Model bindings are host preferences, not an OpenRouter routing configuration.

```sh
python3 scripts/outreach.py --help
python3 scripts/voice.py --help
python3 -m unittest discover -s scripts -p 'test_*.py'
```

See [SKILL.md](SKILL.md) for instructions and [pipeline.md](references/pipeline.md) for configuration and budget controls. Run data and credentials stay private. MIT licensed; adapted-source attribution is in [NOTICE](NOTICE).
