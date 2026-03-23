## Dota 2 Draft Assistant (Python CLI)

This is a small Python command-line tool that suggests Dota 2 heroes during the draft phase.

It:
- Asks for your **rank** and the **role** you want to pick for (carry, mid, offlane, soft support, hard support).
- Lets you enter your team and the enemy team's current picks.
- Uses a simple **rule-based engine** (counters, lane matchups, synergies, and team needs) to:
  - Recommend **3–5 best overall picks**.
  - Recommend **3 picks focused on lane matchups**.
  - Recommend **2 picks focused on team needs and synergies**.

### Requirements

- Python 3.10 or newer (standard library only).

### Installation

In the project root:

```bash
python -m venv .venv
.venv\Scripts\activate  # on Windows
pip install -e .
```

Or just run with the system Python:

```bash
python main.py
```

### Usage

Interactive mode:

```bash
python main.py
```

You will be prompted for:
- Your **rank**.
- The **role** you want to pick for.
- Your current team picks.
- The enemy team's current picks.

The assistant will then print:
- Top overall picks.
- Best lane matchup picks.
- Team synergy & composition picks.

