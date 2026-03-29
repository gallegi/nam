# Research Assistant Agent

A small Python agent for three workflows:

- **Paper reading** (summary, critique, reproducibility checklist)
- **Brainstorming** (idea generation, prioritization, validation plan)
- **Coding support** (design, implementation suggestions, tests)

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install openai
export OPENAI_API_KEY=your_key_here
```

## Usage

One-shot mode:

```bash
python research_assistant.py paper "Summarize this abstract" --context "<paste abstract>"
python research_assistant.py brainstorm "Ideas for low-cost eval of RAG quality"
python research_assistant.py code "Write a Python parser for arXiv metadata"
```

Interactive mode:

```bash
python research_assistant.py paper --repl
```

Inside REPL:

- `/mode paper`
- `/mode brainstorm`
- `/mode code`
- `/exit`

## Notes

- Default model is `gpt-5` (override with `--model` or `OPENAI_MODEL`).
- The script prints clear errors when dependency/API key is missing.
