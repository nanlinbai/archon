"""
Example: DAG-based research report generation workflow.
"""

from archon import Archon
from archon.workflow.dag import DAGDefinition, DAGNode


def main():
    archon = Archon(
        providers={
            "deepseek": {"api_key": "sk-your-key-here"},
        }
    )

    # Define a research workflow as a DAG
    research_dag = DAGDefinition(
        name="AI Market Research Report",
        description="Generate a comprehensive market research report on AI agents.",
        nodes=[
            DAGNode(
                id="research",
                agent="researcher",
                task="Research the current state of AI agent frameworks in 2026. "
                     "Cover: LangChain, CrewAI, AutoGen, OpenClaw, and others.",
            ),
            DAGNode(
                id="analyze",
                agent="data_analyst",
                task="Analyze the research findings and identify key trends, "
                     "market size estimates, and competitive landscape.",
                depends_on=["research"],
            ),
            DAGNode(
                id="write",
                agent="writer",
                task="Write a comprehensive market research report based on the analysis.",
                depends_on=["analyze"],
            ),
            DAGNode(
                id="review",
                agent="proofreader",
                task="Proofread and polish the final report for publication.",
                depends_on=["write"],
            ),
        ],
    )

    results = archon.dag_executor.execute(research_dag, archon)
    for node_id, output in results.items():
        print(f"\n{'='*60}")
        print(f"Node: {node_id}")
        print(f"{'='*60}")
        print(output[:500])


if __name__ == "__main__":
    main()
