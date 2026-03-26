# Unified Agent-Task Optimization Platform

Dynamic agent-task matching with validation testing.

## Installation

```bash
pip install -r requirements.txt
```

Requires `agent_representation_broker` from sibling artifact.

## Usage

```bash
python3 main.py demo                    # Interactive demo
python3 main.py register-agent ID --capabilities a,b,c
python3 main.py submit-task ID --requirements a,b,c
python3 main.py batch-match             # Match all
python3 main.py match-agent ID          # Show agent's tasks
python3 main.py match-task ID           # Show task's agents
python3 main.py status [--json]         # Show broker state
python3 main.py validate AGENT TASK     # Check match
python3 main.py test --validate         # Run tests
```

## Verification

```bash
python3 main.py --help
python3 main.py demo
python3 main.py test --validate
```
