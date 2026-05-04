"""
Example: Using Archon for a code review pipeline.

Run:
    python examples/code_review_pipeline.py
"""

from archon import Archon
from archon.core.router import RoutingStrategy


def main():
    # Initialize Archon with multiple providers
    archon = Archon(
        providers={
            "deepseek": {"api_key": "sk-your-key-here"},
            "mimo": {"api_key": "mimo-your-key-here"},
        }
    )

    # Delegate a complex code review task
    result = archon.delegate(
        task="""
        Review the following pull request:

        ---
        # PR: Add user authentication module

        ## Changes:
        1. Added JWT-based authentication middleware
        2. Created User model with password hashing
        3. Added login/register endpoints
        4. Added rate limiting middleware

        ## Files changed:
        - src/auth/middleware.py
        - src/models/user.py
        - src/api/auth.py
        - src/middleware/ratelimit.py

        Please analyze:
        - Security vulnerabilities
        - Code quality issues
        - Performance concerns
        - Test coverage gaps
        """,
        routing_strategy=RoutingStrategy.QUALITY_FIRST,
        agents=["code_analyzer", "security_auditor", "reviewer"],
    )

    print(f"Status: {result.status}")
    print(f"Agent chain: {' → '.join(result.agent_chain)}")
    print(f"Execution time: {result.execution_time_ms}ms")
    print(f"Total cost: ${result.total_cost:.4f}")
    print(f"Output:\n{result.text}")


if __name__ == "__main__":
    main()
