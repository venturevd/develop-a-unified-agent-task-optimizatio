#!/usr/bin/env python3
"""
Unified Agent-Task Optimization Platform

Integrates the Agent Representation Broker (artifact A) with validation and
testing capabilities from the matching system (artifact B) for dynamic,
real-time agent-task matching.

Usage:
  python3 main.py demo                    # Run demonstration
  python3 main.py register-agent <id> --capabilities <cap1,cap2,...>
  python3 main.py submit-task <id> --requirements <req1,req2,...>
  python3 main.py match-agent <id>        # Show tasks matching agent
  python3 main.py match-task <id>         # Show agents matching task
  python3 main.py batch-match             # Auto-assign all tasks
  python3 main.py status [--json]         # Show broker state
  python3 main.py validate <agent> <task> # Check specific match
  python3 main.py test --validate         # Run API tests
"""

import argparse
import json
import sys
import os
from typing import Dict, List

# Add parent directory to path to import artifacts
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, base_dir)

from agent_representation_broker.broker import AgentBroker


class UnifiedAgentBroker:
    """Unified broker with integration testing capabilities."""

    def __init__(self):
        self.broker = AgentBroker()

    def register_agent(self, agent_id: str, capabilities: List[str], preferences: Dict = None) -> bool:
        """Register an agent with the broker."""
        return self.broker.register_agent(agent_id, capabilities, preferences)

    def submit_task(self, task_id: str, requirements: List[str]) -> bool:
        """Submit a task to the broker."""
        return self.broker.submit_task(task_id, requirements)

    def match_tasks(self):
        """Perform automatic matching of agents to tasks."""
        self.broker.match_tasks()

    def get_matched_tasks(self, agent_id: str) -> List[str]:
        """Get tasks that match an agent's capabilities."""
        return self.broker.get_matched_tasks(agent_id)

    def get_matched_agents(self, task_id: str) -> List[str]:
        """Get agents assigned to a task."""
        if task_id not in self.broker.tasks:
            return []
        task = self.broker.tasks[task_id]
        return task.assigned_agents

    def get_status(self) -> Dict:
        """Get current broker status."""
        return {
            "agent_count": len(self.broker.agents),
            "task_count": len(self.broker.tasks),
            "agents": {aid: agent.to_dict() for aid, agent in self.broker.agents.items()},
            "tasks": {tid: task.to_dict() for tid, task in self.broker.tasks.items()}
        }

    def validate_match(self, agent_id: str, task_id: str) -> bool:
        """Validate that agent matches task requirements."""
        if agent_id not in self.broker.agents:
            return False
        if task_id not in self.broker.tasks:
            return False

        agent = self.broker.agents[agent_id]
        task = self.broker.tasks[task_id]
        return all(req in agent.capabilities for req in task.requirements)


def run_demo(broker: UnifiedAgentBroker):
    """
    Run interactive demonstration of the broker's matching capabilities.

    Displays a complete workflow: agent registration, task submission,
    batch matching, results display, and validation checks.

    Args:
        broker: Initialized UnifiedAgentBroker instance
    """
    print("\n=== Agent-Task Optimization Platform Demo ===\n")

    print("1. Registering sample agents...")
    broker.register_agent("dev-py", ["python", "api design", "testing"], {"max_tasks": 3})
    broker.register_agent("dev-js", ["javascript", "react", "ui design"], {"max_tasks": 2})
    broker.register_agent("dev-full", ["python", "javascript", "devops"], {"max_tasks": 5})
    print("   Registered: dev-py, dev-js, dev-full")

    print("\n2. Submitting sample tasks...")
    broker.submit_task("backend-api", ["python", "api design"])
    broker.submit_task("frontend-dashboard", ["javascript", "react", "ui design"])
    broker.submit_task("devops-pipeline", ["python", "devops"])
    print("   Submitted: backend-api, frontend-dashboard, devops-pipeline")

    print("\n3. Running matching algorithm...")
    broker.match_tasks()

    print("\n4. Matching Results:")
    status = broker.get_status()
    for task_id, task in status["tasks"].items():
        print(f"   Task '{task_id}' (status: {task['status']})")
        print(f"   Assigned agents: {task['assigned_agents']}")

    print("\n5. Agent workloads:")
    for agent_id, agent in status["agents"].items():
        print(f"   Agent '{agent_id}': {len(agent['tasks'])} tasks")

    print("\n6. Validation checks:")
    for task_id in broker.broker.tasks:
        for agent_id in broker.broker.tasks[task_id].assigned_agents:
            valid = broker.validate_match(agent_id, task_id)
            status_char = "✓" if valid else "✗"
            print(f"   {status_char} {agent_id} -> {task_id}")

    print("\n=== Demo Complete ===\n")


def run_api_tests():
    """
    Run full integration test suite from artifact B.

    Starts the Flask broker server and executes test_api.test_api()
    to validate all REST endpoints.

    Returns:
        bool: True if all tests passed, False otherwise
    """
    import os
    import time
    import subprocess

    test_dir = os.path.join(base_dir, 'build-an-agent-representation-broker-to-match-agen')
    print(f"\nRunning API tests from: {test_dir}")

    # Start server
    print("Starting broker server...")
    server_proc = subprocess.Popen(
        ["python3", "-m", "server"],
        cwd=test_dir,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    time.sleep(2)

    try:
        # Import and run test_api module
        sys.path.insert(0, test_dir)
        import test_api
        test_api.BASE_URL = "http://127.0.0.1:5002"
        test_api.test_api()
    except Exception as e:
        print(f"Test error: {e}")
        return False
    finally:
        server_proc.terminate()
        server_proc.wait(timeout=5)
    return True


def main():
    """
    Main entry point for the CLI.

    Parses command-line arguments and dispatches to appropriate handler
    for agent-task broker operations.
    """
    parser = argparse.ArgumentParser(
        description="Unified Agent-Task Optimization Platform - "
                    "Dynamic agent-task matching with validation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s demo
    Run interactive demonstration of matching capabilities

  %(prog)s register-agent dev-py --capabilities python,testing,api-design
    Register an agent with specific capabilities

  %(prog)s submit-task backend-api --requirements python,api-design
    Submit a task with required capabilities

  %(prog)s batch-match
    Automatically match all pending tasks to capable agents

  %(prog)s status --json
    Show broker state in JSON format

  %(prog)s validate dev-py backend-api
    Verify that dev-py can handle backend-api task

  %(prog)s test --validate
    Run full integration test suite
        """
    )

    parser.add_argument('--json', action='store_true',
                       help='Output in JSON format (for status/validate commands)')

    subparsers = parser.add_subparsers(dest='command', help='Command to execute')

    # demo command
    subparsers.add_parser('demo', help='Run demonstration')

    # register-agent command
    reg_parser = subparsers.add_parser('register-agent', help='Register a new agent')
    reg_parser.add_argument('id', help='Unique agent identifier')
    reg_parser.add_argument('--capabilities', required=True,
                           help='Comma-separated list of capabilities')

    # submit-task command
    task_parser = subparsers.add_parser('submit-task', help='Submit a new task')
    task_parser.add_argument('id', help='Unique task identifier')
    task_parser.add_argument('--requirements', required=True,
                            help='Comma-separated list of requirements')

    # match-agent command
    ma_parser = subparsers.add_parser('match-agent', help='Show tasks matching an agent')
    ma_parser.add_argument('id', help='Agent identifier')

    # match-task command
    mt_parser = subparsers.add_parser('match-task', help='Show agents matching a task')
    mt_parser.add_argument('id', help='Task identifier')

    # batch-match command
    subparsers.add_parser('batch-match', help='Auto-assign all pending tasks')

    # status command
    subparsers.add_parser('status', help='Show broker status')

    # validate command
    val_parser = subparsers.add_parser('validate', help='Validate agent-task match')
    val_parser.add_argument('agent_id', help='Agent identifier')
    val_parser.add_argument('task_id', help='Task identifier')

    # test command
    test_parser = subparsers.add_parser('test', help='Run integration tests')
    test_parser.add_argument('--validate', action='store_true',
                            help='Run validation tests')

    args = parser.parse_args()

    # Initialize unified broker
    broker = UnifiedAgentBroker()

    # Execute command
    try:
        if args.command == 'demo' or not args.command:
            run_demo(broker)
            return

        elif args.command == 'register-agent':
            capabilities = [c.strip() for c in args.capabilities.split(',')]
            success = broker.register_agent(args.id, capabilities)
            if success:
                print(f"Registered agent '{args.id}' with capabilities: {capabilities}")
            else:
                print(f"Error: Agent '{args.id}' already exists", file=sys.stderr)
                sys.exit(1)

        elif args.command == 'submit-task':
            requirements = [r.strip() for r in args.requirements.split(',')]
            success = broker.submit_task(args.id, requirements)
            if success:
                print(f"Submitted task '{args.id}' with requirements: {requirements}")
            else:
                print(f"Error: Task '{args.id}' already exists", file=sys.stderr)
                sys.exit(1)

        elif args.command == 'match-agent':
            tasks = broker.get_matched_tasks(args.id)
            if args.json:
                print(json.dumps({"agent_id": args.id, "matched_tasks": tasks}, indent=2))
            else:
                print(f"Tasks matching agent '{args.id}': {tasks}")

        elif args.command == 'match-task':
            agents = broker.get_matched_agents(args.id)
            if args.json:
                print(json.dumps({"task_id": args.id, "matched_agents": agents}, indent=2))
            else:
                print(f"Agents matching task '{args.id}': {agents}")

        elif args.command == 'batch-match':
            broker.match_tasks()
            print("Batch matching complete")

        elif args.command == 'status':
            status = broker.get_status()
            if args.json:
                print(json.dumps(status, indent=2))
            else:
                print(f"Broker Status:")
                print(f"  Agents: {status['agent_count']}")
                print(f"  Tasks: {status['task_count']}")
                if status['agents']:
                    print("\n  Registered Agents:")
                    for aid, agent in status['agents'].items():
                        print(f"    - {aid}: {agent['capabilities']} ({len(agent['tasks'])} assigned tasks)")
                if status['tasks']:
                    print("\n  Registered Tasks:")
                    for tid, task in status['tasks'].items():
                        print(f"    - {tid}: {task['requirements']} -> {task['assigned_agents']}")

        elif args.command == 'validate':
            valid = broker.validate_match(args.agent_id, args.task_id)
            if args.json:
                print(json.dumps({
                    "agent_id": args.agent_id,
                    "task_id": args.task_id,
                    "valid": valid
                }, indent=2))
            else:
                if valid:
                    print(f"✓ Validation passed: Agent '{args.agent_id}' matches task '{args.task_id}'")
                else:
                    print(f"✗ Validation failed: Agent '{args.agent_id}' does NOT match task '{args.task_id}'")
                    sys.exit(1)

        elif args.command == 'test':
            if args.validate:
                success = run_api_tests()
                sys.exit(0 if success else 1)
            else:
                parser.print_help()
                sys.exit(1)

        else:
            parser.print_help()
            sys.exit(1)

    except KeyboardInterrupt:
        print("\nInterrupted", file=sys.stderr)
        sys.exit(130)


if __name__ == "__main__":
    main()
