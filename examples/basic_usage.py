#!/usr/bin/env python3
"""
Basic Usage Examples for Federatora.ai Skills Integration

This script demonstrates common usage patterns for the Claude Skills
integration with Federatora.ai vNext.

Requirements:
    pip install anthropic pyyaml aiofiles
"""

import asyncio
import json
import os
from pathlib import Path


# Mock implementations for demonstration
# In production, import from your actual implementation

class SkillLoader:
    """Simplified Skill loader for demonstration"""

    def __init__(self, skills_path: str, registry_path: str):
        self.skills_path = Path(skills_path)
        with open(registry_path) as f:
            self.registry = json.load(f)

    def get_skill(self, skill_name: str) -> dict:
        """Load Skill metadata"""
        return self.registry["skills"].get(skill_name)

    def match_capability(self, intent: dict) -> str:
        """Match intent to Skill"""
        operation = intent.get("operation")
        file_format = intent.get("format")

        for skill_name, metadata in self.registry["skills"].items():
            if (operation in metadata.get("capabilities", []) and
                file_format in metadata.get("inputFormats", [])):
                return skill_name

        raise ValueError(f"No Skill found for {operation} on {file_format}")


class MockClaudeClient:
    """Mock Claude client for demonstration"""

    async def execute(self, prompt: str, max_tokens: int = 4000) -> dict:
        """Simulate Claude API call"""
        print(f"\n[Mock LLM] Executing with prompt length: {len(prompt)} chars")
        await asyncio.sleep(0.5)  # Simulate API latency

        return {
            "content": json.dumps({
                "output": "Mock result - replace with actual Claude API call",
                "validation": {"status": "success"},
                "notes": "This is a demonstration"
            }),
            "usage": {
                "total_tokens": max_tokens // 10
            }
        }


# Example 1: Basic Skill Execution
async def example_1_basic_execution():
    """Example 1: Execute a simple Skill operation"""

    print("\n" + "="*60)
    print("EXAMPLE 1: Basic Skill Execution")
    print("="*60)

    # Initialize
    loader = SkillLoader(
        skills_path="mnt/skills/public",
        registry_path="registry.json"
    )

    # Match intent to Skill
    intent = {
        "operation": "extract",
        "format": ".pdf",
        "file": "sample.pdf"
    }

    skill_name = loader.match_capability(intent)
    print(f"\n✓ Matched Skill: {skill_name}")

    # Load Skill
    skill = loader.get_skill(skill_name)
    print(f"  Name: {skill['name']}")
    print(f"  Capabilities: {', '.join(skill['capabilities'][:5])}")

    # Execute (mock)
    client = MockClaudeClient()
    result = await client.execute(
        prompt=f"Execute {intent['operation']} on {intent['file']}",
        max_tokens=skill['estimatedTokens']
    )

    print(f"\n✓ Execution complete")
    print(f"  Tokens used: {result['usage']['total_tokens']}")


# Example 2: Intent Parsing from Natural Language
async def example_2_intent_parsing():
    """Example 2: Parse natural language into structured intent"""

    print("\n" + "="*60)
    print("EXAMPLE 2: Intent Parsing")
    print("="*60)

    user_input = "Extract all tables from the Q3 financial report PDF"

    # In production, this would use Claude for semantic understanding
    # For this example, we'll use simple pattern matching

    print(f"\nUser input: '{user_input}'")

    # Simple pattern matching (replace with LLM in production)
    intent = {
        "operation": "extract",
        "format": ".pdf",
        "params": {
            "extract_type": "tables",
            "filter": "financial"
        },
        "confidence": 0.85
    }

    print(f"\n✓ Parsed intent:")
    print(f"  Operation: {intent['operation']}")
    print(f"  Format: {intent['format']}")
    print(f"  Confidence: {intent['confidence']:.0%}")
    print(f"  Parameters: {json.dumps(intent['params'], indent=4)}")


# Example 3: Multi-step Operation Chain
async def example_3_operation_chain():
    """Example 3: Execute a chain of dependent operations"""

    print("\n" + "="*60)
    print("EXAMPLE 3: Multi-step Operation Chain")
    print("="*60)

    steps = [
        {
            "step": 1,
            "description": "Extract tables from PDF",
            "skill": "pdf",
            "operation": "extract",
            "params": {"file": "report.pdf", "extract_type": "tables"}
        },
        {
            "step": 2,
            "description": "Create Excel with extracted data",
            "skill": "xlsx",
            "operation": "create",
            "params": {"tables": "{{step_1_output}}", "with_formulas": True}
        },
        {
            "step": 3,
            "description": "Generate PowerPoint summary",
            "skill": "pptx",
            "operation": "create",
            "params": {"data": "{{step_2_output}}", "template": "executive"}
        }
    ]

    print(f"\nExecuting {len(steps)}-step chain:")

    context = {}
    client = MockClaudeClient()

    for step in steps:
        print(f"\n  Step {step['step']}: {step['description']}")
        print(f"    Skill: {step['skill']}")
        print(f"    Operation: {step['operation']}")

        # Merge context
        params = step['params'].copy()
        for key, value in params.items():
            if isinstance(value, str) and value.startswith("{{"):
                context_key = value.strip("{}")
                if context_key in context:
                    params[key] = context[context_key]

        # Execute
        result = await client.execute(
            prompt=f"Step {step['step']}: {step['description']}",
            max_tokens=5000
        )

        # Store output in context
        context[f"step_{step['step']}_output"] = "mock_output"

        print(f"    ✓ Complete")

    print(f"\n✓ All steps completed successfully")


# Example 4: Load Balancing Across Instances
async def example_4_load_balancing():
    """Example 4: Demonstrate load balancing across instances"""

    print("\n" + "="*60)
    print("EXAMPLE 4: Load Balancing")
    print("="*60)

    instances = [
        {"id": "claude-1", "load": 0.3, "region": "us-west-1"},
        {"id": "claude-2", "load": 0.7, "region": "us-west-1"},
        {"id": "claude-3", "load": 0.5, "region": "us-east-1"},
    ]

    print("\nCurrent instance status:")
    for inst in instances:
        print(f"  {inst['id']}: {inst['load']:.0%} load ({inst['region']})")

    # Simple least-loaded strategy
    selected = min(instances, key=lambda x: x['load'])

    print(f"\n✓ Selected instance: {selected['id']}")
    print(f"  Reason: Lowest load ({selected['load']:.0%})")


# Example 5: Error Handling and Retries
async def example_5_error_handling():
    """Example 5: Demonstrate error handling and retry logic"""

    print("\n" + "="*60)
    print("EXAMPLE 5: Error Handling")
    print("="*60)

    max_retries = 3
    retry_delay = 2

    print(f"\nExecuting with retry logic (max {max_retries} attempts)")

    for attempt in range(max_retries):
        print(f"\n  Attempt {attempt + 1}/{max_retries}")

        try:
            # Simulate operation that might fail
            client = MockClaudeClient()
            result = await client.execute("Test operation", max_tokens=1000)

            print(f"    ✓ Success")
            break

        except Exception as e:
            print(f"    ✗ Failed: {e}")

            if attempt < max_retries - 1:
                print(f"    ⟳ Retrying in {retry_delay}s...")
                await asyncio.sleep(retry_delay)
                retry_delay *= 2  # Exponential backoff
            else:
                print(f"    ✗ All retries exhausted")


# Example 6: Streaming Large Operations
async def example_6_streaming():
    """Example 6: Stream results for large operations"""

    print("\n" + "="*60)
    print("EXAMPLE 6: Streaming Results")
    print("="*60)

    print("\nProcessing large document with streaming...")

    # Simulate streaming chunks
    chunks = [
        "Extracting page 1...",
        "Extracting page 2...",
        "Extracting page 3...",
        "Processing tables...",
        "Finalizing output..."
    ]

    for i, chunk in enumerate(chunks):
        print(f"  [{i+1}/{len(chunks)}] {chunk}")
        await asyncio.sleep(0.3)  # Simulate processing time

    print("\n✓ Streaming complete")


# Example 7: Registry Usage
async def example_7_registry_usage():
    """Example 7: Work with the Skill registry"""

    print("\n" + "="*60)
    print("EXAMPLE 7: Skill Registry Usage")
    print("="*60)

    # Check if registry exists
    registry_path = Path("registry.json")

    if not registry_path.exists():
        print("\n⚠ Registry not found. Building registry...")
        print("\nRun: python scripts/build_registry.py --verbose")
        print("\nFor this example, we'll create a minimal registry...")

        minimal_registry = {
            "version": "1.0",
            "skills": {
                "pdf": {
                    "name": "PDF Processing",
                    "capabilities": ["extract", "merge", "split"],
                    "inputFormats": [".pdf"],
                    "estimatedTokens": 5000
                }
            }
        }

        with open(registry_path, 'w') as f:
            json.dump(minimal_registry, f, indent=2)

        print("✓ Minimal registry created")

    # Load and display registry
    with open(registry_path) as f:
        registry = json.load(f)

    print(f"\nRegistry version: {registry.get('version', 'unknown')}")
    print(f"Skills registered: {len(registry.get('skills', {}))}")

    print("\nAvailable Skills:")
    for name, meta in registry.get("skills", {}).items():
        print(f"\n  {name}:")
        print(f"    Name: {meta.get('name', 'N/A')}")
        print(f"    Capabilities: {', '.join(meta.get('capabilities', [])[:5])}")
        print(f"    Formats: {', '.join(meta.get('inputFormats', []))}")
        print(f"    Est. tokens: {meta.get('estimatedTokens', 0):,}")


# Main function to run all examples
async def main():
    """Run all examples"""

    print("\n" + "="*70)
    print("  Claude Skills + Federatora.ai Integration - Usage Examples")
    print("="*70)

    examples = [
        ("Basic Execution", example_1_basic_execution),
        ("Intent Parsing", example_2_intent_parsing),
        ("Operation Chain", example_3_operation_chain),
        ("Load Balancing", example_4_load_balancing),
        ("Error Handling", example_5_error_handling),
        ("Streaming", example_6_streaming),
        ("Registry Usage", example_7_registry_usage),
    ]

    print("\nAvailable examples:")
    for i, (name, _) in enumerate(examples, 1):
        print(f"  {i}. {name}")

    print("\nRunning all examples...\n")

    for name, example_func in examples:
        try:
            await example_func()
            await asyncio.sleep(0.5)  # Brief pause between examples
        except Exception as e:
            print(f"\n✗ Example failed: {e}")

    print("\n" + "="*70)
    print("All examples completed!")
    print("="*70)
    print("\nNext steps:")
    print("  1. Build registry: python scripts/build_registry.py --verbose")
    print("  2. Configure Federatora: cp config/federatora.example.yaml config/federatora.yaml")
    print("  3. Set API key: export ANTHROPIC_API_KEY='your-key'")
    print("  4. Implement actual Claude client integration")
    print("  5. Deploy Intent-based UI")
    print("\nSee FEDERATORA_INTEGRATION_GUIDE.md for detailed documentation.")
    print()


if __name__ == "__main__":
    asyncio.run(main())
