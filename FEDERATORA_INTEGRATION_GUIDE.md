# F8Next Federatora.ai vNext Integration Guide
## Leveraging Claude Skills for Lightweight LLM Integration and Intent-based UI

**Version:** 1.0
**Last Updated:** 2025-11-14
**Target Audience:** Developers integrating Claude Skills with F8Next Federatora.ai vNext

---

## Table of Contents

1. [Introduction](#introduction)
2. [Understanding the Skills Architecture](#understanding-the-skills-architecture)
3. [Integration Architecture Overview](#integration-architecture-overview)
4. [Lightweight Integration Patterns](#lightweight-integration-patterns)
5. [LLM Wrapper Implementation](#llm-wrapper-implementation)
6. [Intent-based UI Framework](#intent-based-ui-framework)
7. [Implementation Guide](#implementation-guide)
8. [Code Examples](#code-examples)
9. [Best Practices](#best-practices)
10. [Troubleshooting](#troubleshooting)

---

## Introduction

This guide demonstrates how to leverage the **Claude Skills architecture** to create a lightweight, efficient integration with **F8Next Federatora.ai vNext**. The integration enables:

- **Intent-driven interactions** between users and document processing capabilities
- **Federated AI coordination** across multiple AI agents and services
- **Minimal overhead** through smart skill routing and caching
- **Seamless LLM integration** for natural language document manipulation

### Why This Matters

Traditional document processing systems require explicit commands and detailed parameter specifications. With Skills + Federatora.ai + Intent-based UI, users can express their goals naturally, and the system intelligently routes requests to the appropriate Skills while maintaining federation across multiple AI instances.

---

## Understanding the Skills Architecture

### What are Claude Skills?

**Skills** are self-contained, specialized knowledge packages that enable Claude to perform specific tasks. Each Skill contains:

```
skill/
├── SKILL.md              # Frontmatter (name, description) + documentation
├── *.md                  # Detailed technical guides
├── scripts/              # Python/JavaScript utilities
├── schemas/              # XML/JSON schema definitions
└── templates/            # Reusable code templates
```

### Core Skills Available

| Skill | Purpose | Key Capabilities |
|-------|---------|------------------|
| **PDF** | PDF manipulation | Extract text/tables, merge/split, forms, OCR |
| **DOCX** | Word processing | Create/edit with tracked changes, comments |
| **XLSX** | Spreadsheet processing | Formulas, formatting, data analysis |
| **PPTX** | Presentation creation | Layouts, templates, design automation |

### Skills Design Principles

1. **Self-contained**: Each Skill is independent with minimal external dependencies
2. **Workflow-oriented**: Structured decision trees guide usage
3. **Validation-first**: Always validate outputs before returning
4. **Format preservation**: Maintain document integrity during operations
5. **Tool selection**: Choose appropriate tools based on task (create vs. edit)

---

## Integration Architecture Overview

### The Three-Layer Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Intent-based UI Layer                     │
│  (Natural language input, context understanding, feedback)   │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              F8Next Federatora.ai vNext Layer                │
│  (Agent coordination, load balancing, skill routing)         │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   Claude Skills Layer                        │
│  (Document processing, validation, transformation)           │
└─────────────────────────────────────────────────────────────┘
```

### Integration Flow

```
User Intent → Intent Parser → Federatora.ai Router → Skill Executor → Validator → Response
     ↓              ↓                    ↓                   ↓            ↓          ↓
"Create a       Identify:           Select optimal      Execute:     Check:    Return:
 report with    - Operation         Claude instance     - unpack.py  - XML     document
 Q3 data"       - Files needed      - Skill required    - edit       - format  + metadata
                - Context           - Resource load     - pack.py    - errors
```

---

## Lightweight Integration Patterns

### Pattern 1: Skill Metadata Registry

Instead of loading all Skills into memory, maintain a lightweight registry:

```json
{
  "skills": {
    "pdf": {
      "name": "PDF Processing",
      "description": "Extract text/tables, merge/split, forms, OCR",
      "capabilities": ["extract", "merge", "split", "ocr", "forms"],
      "inputFormats": [".pdf"],
      "outputFormats": [".pdf", ".txt", ".json", ".csv"],
      "estimatedTokens": 5000,
      "averageLatency": "2.3s",
      "dependencies": ["pdfplumber", "pypdf", "pytesseract"]
    },
    "docx": {
      "name": "Word Document Processing",
      "description": "Create/edit Word documents with tracked changes",
      "capabilities": ["create", "edit", "track-changes", "comments"],
      "inputFormats": [".docx"],
      "outputFormats": [".docx", ".md", ".html"],
      "estimatedTokens": 8000,
      "averageLatency": "3.1s",
      "dependencies": ["python-docx", "pandoc", "lxml"]
    },
    "xlsx": {
      "name": "Spreadsheet Processing",
      "description": "Create/edit Excel with formulas and formatting",
      "capabilities": ["create", "edit", "formulas", "charts"],
      "inputFormats": [".xlsx", ".csv"],
      "outputFormats": [".xlsx", ".csv", ".json"],
      "estimatedTokens": 6000,
      "averageLatency": "2.8s",
      "dependencies": ["openpyxl", "pandas"]
    },
    "pptx": {
      "name": "Presentation Processing",
      "description": "Create/edit PowerPoint presentations",
      "capabilities": ["create", "edit", "templates", "thumbnails"],
      "inputFormats": [".pptx", ".html"],
      "outputFormats": [".pptx", ".pdf", ".png"],
      "estimatedTokens": 7500,
      "averageLatency": "4.2s",
      "dependencies": ["python-pptx", "html2pptx", "Pillow"]
    }
  }
}
```

### Pattern 2: Lazy Loading with Caching

```python
class SkillLoader:
    """Lazy-load Skills only when needed, cache for reuse"""

    def __init__(self, skills_path: str, cache_ttl: int = 3600):
        self.skills_path = skills_path
        self.cache_ttl = cache_ttl
        self.cache = {}  # {skill_name: (content, timestamp)}
        self.registry = self._load_registry()

    def _load_registry(self) -> dict:
        """Load lightweight metadata only"""
        registry_path = os.path.join(self.skills_path, "registry.json")
        with open(registry_path) as f:
            return json.load(f)

    def get_skill(self, skill_name: str) -> dict:
        """Load Skill content on-demand with caching"""
        if skill_name in self.cache:
            content, timestamp = self.cache[skill_name]
            if time.time() - timestamp < self.cache_ttl:
                return content

        # Load Skill content
        skill_path = os.path.join(self.skills_path, skill_name, "SKILL.md")
        with open(skill_path) as f:
            content = self._parse_skill(f.read())

        self.cache[skill_name] = (content, time.time())
        return content

    def match_capability(self, intent: dict) -> str:
        """Match user intent to appropriate Skill"""
        operation = intent.get("operation")
        file_format = intent.get("format")

        for skill_name, metadata in self.registry["skills"].items():
            if (operation in metadata["capabilities"] and
                file_format in metadata["inputFormats"]):
                return skill_name

        raise ValueError(f"No Skill found for {operation} on {file_format}")
```

### Pattern 3: Federated Skill Routing

```python
class FederatoraSkillRouter:
    """Route Skill requests across federated Claude instances"""

    def __init__(self, federatora_config: dict):
        self.instances = federatora_config["instances"]
        self.skill_loader = SkillLoader(federatora_config["skills_path"])
        self.load_balancer = LoadBalancer(self.instances)

    async def route_intent(self, intent: dict) -> dict:
        """
        Route user intent to optimal Claude instance with appropriate Skill

        Args:
            intent: {
                "operation": "extract_tables",
                "format": ".pdf",
                "file": "report.pdf",
                "context": "Extract Q3 financial tables"
            }

        Returns:
            {
                "instance_id": "claude-us-west-2-03",
                "skill": "pdf",
                "estimated_tokens": 5000,
                "estimated_latency": 2.3
            }
        """
        # Match intent to Skill
        skill_name = self.skill_loader.match_capability(intent)
        skill_metadata = self.skill_loader.registry["skills"][skill_name]

        # Find optimal instance
        instance = await self.load_balancer.select_instance(
            required_tokens=skill_metadata["estimatedTokens"],
            required_memory=self._estimate_memory(intent),
            skill_name=skill_name
        )

        return {
            "instance_id": instance["id"],
            "skill": skill_name,
            "skill_metadata": skill_metadata,
            "estimated_tokens": skill_metadata["estimatedTokens"],
            "estimated_latency": skill_metadata["averageLatency"]
        }

    def _estimate_memory(self, intent: dict) -> int:
        """Estimate memory requirements based on file size"""
        if "file" in intent:
            file_size = os.path.getsize(intent["file"])
            return file_size * 3  # Buffer for processing
        return 10 * 1024 * 1024  # Default 10MB
```

---

## LLM Wrapper Implementation

### Wrapper Design Goals

1. **Transparent**: Skills work identically whether called directly or through wrapper
2. **Efficient**: Minimal overhead, stream responses when possible
3. **Observable**: Log all interactions for debugging and optimization
4. **Resilient**: Retry logic, fallback instances, graceful degradation

### Core Wrapper Implementation

```python
class ClaudeSkillWrapper:
    """
    Lightweight wrapper for Claude Skills that integrates with Federatora.ai
    """

    def __init__(self, config: dict):
        self.config = config
        self.skill_loader = SkillLoader(config["skills_path"])
        self.router = FederatoraSkillRouter(config["federatora"])
        self.llm_client = self._initialize_client()
        self.telemetry = TelemetryCollector()

    async def execute_skill(
        self,
        skill_name: str,
        operation: str,
        params: dict,
        context: str = None
    ) -> dict:
        """
        Execute a Skill operation with full observability

        Args:
            skill_name: Name of the Skill (pdf, docx, xlsx, pptx)
            operation: Specific operation (extract, create, edit, etc.)
            params: Operation-specific parameters
            context: Optional natural language context

        Returns:
            {
                "success": bool,
                "result": Any,
                "metadata": {
                    "instance_id": str,
                    "tokens_used": int,
                    "latency_ms": int,
                    "skill_version": str
                }
            }
        """
        start_time = time.time()

        try:
            # Create intent from parameters
            intent = {
                "operation": operation,
                "skill": skill_name,
                "params": params,
                "context": context
            }

            # Route to optimal instance
            routing = await self.router.route_intent(intent)

            # Load Skill prompt
            skill_content = self.skill_loader.get_skill(skill_name)

            # Build LLM prompt
            prompt = self._build_prompt(
                skill_content=skill_content,
                operation=operation,
                params=params,
                context=context
            )

            # Execute on Claude instance
            response = await self.llm_client.execute(
                instance_id=routing["instance_id"],
                prompt=prompt,
                max_tokens=routing["estimated_tokens"]
            )

            # Parse and validate result
            result = self._parse_result(response)
            validated_result = self._validate_result(result, skill_name, operation)

            # Record telemetry
            latency_ms = int((time.time() - start_time) * 1000)
            self.telemetry.record({
                "skill": skill_name,
                "operation": operation,
                "instance_id": routing["instance_id"],
                "tokens_used": response.get("usage", {}).get("total_tokens", 0),
                "latency_ms": latency_ms,
                "success": True
            })

            return {
                "success": True,
                "result": validated_result,
                "metadata": {
                    "instance_id": routing["instance_id"],
                    "tokens_used": response.get("usage", {}).get("total_tokens", 0),
                    "latency_ms": latency_ms,
                    "skill_version": skill_content.get("version", "1.0")
                }
            }

        except Exception as e:
            self.telemetry.record({
                "skill": skill_name,
                "operation": operation,
                "error": str(e),
                "success": False
            })

            return {
                "success": False,
                "error": str(e),
                "metadata": {
                    "latency_ms": int((time.time() - start_time) * 1000)
                }
            }

    def _build_prompt(
        self,
        skill_content: dict,
        operation: str,
        params: dict,
        context: str = None
    ) -> str:
        """Build optimized prompt for Claude"""

        prompt_parts = [
            "You are Claude with specialized Skills for document processing.",
            "",
            f"# Active Skill: {skill_content['name']}",
            skill_content['description'],
            "",
            f"# Requested Operation: {operation}",
            ""
        ]

        # Add relevant documentation sections only
        relevant_docs = self._get_relevant_docs(skill_content, operation)
        prompt_parts.append(relevant_docs)

        # Add operation parameters
        prompt_parts.extend([
            "",
            "# Parameters:",
            json.dumps(params, indent=2),
            ""
        ])

        # Add user context if provided
        if context:
            prompt_parts.extend([
                "# User Context:",
                context,
                ""
            ])

        # Add execution instructions
        prompt_parts.extend([
            "# Instructions:",
            f"1. Execute the {operation} operation using the parameters provided",
            "2. Follow the Skill documentation and best practices",
            "3. Validate your output before returning",
            "4. Return results in JSON format with keys: 'output', 'validation', 'notes'",
            "",
            "Execute now:"
        ])

        return "\n".join(prompt_parts)

    def _get_relevant_docs(self, skill_content: dict, operation: str) -> str:
        """
        Extract only the relevant documentation sections for the operation
        This reduces token usage significantly
        """
        # Map operations to documentation sections
        # This is a simplified example - expand based on actual Skill structure
        section_map = {
            "extract": ["Reading and Analyzing", "Text Extraction"],
            "create": ["Creating New Documents", "Library Usage"],
            "edit": ["Editing Existing Documents", "OOXML Workflow"],
            "merge": ["Advanced Operations", "Merging Documents"],
        }

        relevant_sections = section_map.get(operation, [])
        docs = skill_content.get("documentation", "")

        # Extract relevant sections (simplified - use actual markdown parsing)
        filtered_docs = []
        for section in relevant_sections:
            if section in docs:
                # Extract section content
                filtered_docs.append(f"## {section}\n{self._extract_section(docs, section)}")

        return "\n\n".join(filtered_docs) if filtered_docs else docs[:2000]  # Fallback to first 2000 chars

    def _validate_result(self, result: dict, skill_name: str, operation: str) -> dict:
        """Validate operation result before returning"""
        if "output" not in result:
            raise ValueError("Result missing 'output' key")

        # Skill-specific validation
        if skill_name == "xlsx" and operation == "create":
            # Ensure formulas are present, no hardcoded calculations
            if "formulas" not in result.get("validation", {}):
                raise ValueError("XLSX creation must include formulas, not hardcoded values")

        return result
```

### Streaming Support for Large Operations

```python
async def execute_skill_streaming(
    self,
    skill_name: str,
    operation: str,
    params: dict,
    context: str = None
) -> AsyncIterator[dict]:
    """
    Execute Skill with streaming responses for large operations
    Useful for progress updates during long-running tasks
    """

    intent = {
        "operation": operation,
        "skill": skill_name,
        "params": params,
        "context": context
    }

    routing = await self.router.route_intent(intent)
    skill_content = self.skill_loader.get_skill(skill_name)
    prompt = self._build_prompt(skill_content, operation, params, context)

    async for chunk in self.llm_client.execute_streaming(
        instance_id=routing["instance_id"],
        prompt=prompt,
        max_tokens=routing["estimated_tokens"]
    ):
        # Parse incremental updates
        if chunk.get("type") == "content_block_delta":
            yield {
                "type": "progress",
                "content": chunk.get("delta", {}).get("text", "")
            }
        elif chunk.get("type") == "message_complete":
            yield {
                "type": "complete",
                "result": self._parse_result(chunk.get("message"))
            }
```

---

## Intent-based UI Framework

### Intent Parser

```python
class IntentParser:
    """
    Parse natural language user input into structured intents
    Maps user goals to Skills and operations
    """

    def __init__(self, skill_registry: dict):
        self.registry = skill_registry
        self.intent_patterns = self._build_patterns()

    def _build_patterns(self) -> dict:
        """Build regex/semantic patterns for intent matching"""
        return {
            "extract": {
                "patterns": [
                    r"extract (\w+) from",
                    r"get (\w+) from",
                    r"pull out (\w+)"
                ],
                "synonyms": ["retrieve", "obtain", "fetch", "pull"]
            },
            "create": {
                "patterns": [
                    r"create (?:a |an )?(\w+)",
                    r"generate (?:a |an )?(\w+)",
                    r"make (?:a |an )?(\w+)"
                ],
                "synonyms": ["build", "produce", "compose"]
            },
            "edit": {
                "patterns": [
                    r"edit (?:the )?(\w+)",
                    r"modify (?:the )?(\w+)",
                    r"change (?:the )?(\w+)"
                ],
                "synonyms": ["update", "revise", "alter"]
            },
            "merge": {
                "patterns": [
                    r"merge (\w+) files?",
                    r"combine (\w+)",
                    r"join (\w+)"
                ],
                "synonyms": ["concatenate", "unite", "blend"]
            }
        }

    async def parse(self, user_input: str, context: dict = None) -> dict:
        """
        Parse user input into structured intent

        Args:
            user_input: Natural language request
            context: Optional context (files, previous operations, etc.)

        Returns:
            {
                "operation": str,
                "skill": str,
                "format": str,
                "params": dict,
                "confidence": float,
                "alternatives": list
            }
        """

        # Use LLM for semantic understanding
        structured_intent = await self._llm_parse(user_input, context)

        # Validate against Skill registry
        validated_intent = self._validate_intent(structured_intent)

        return validated_intent

    async def _llm_parse(self, user_input: str, context: dict = None) -> dict:
        """Use LLM to parse complex intents"""

        prompt = f"""Parse the following user request into a structured intent.

Available Skills and Operations:
{json.dumps(self.registry, indent=2)}

User Request: {user_input}

Context: {json.dumps(context) if context else 'None'}

Return a JSON object with:
- operation: The primary operation (extract, create, edit, merge, etc.)
- skill: The appropriate Skill name (pdf, docx, xlsx, pptx)
- format: The file format
- params: Object containing operation-specific parameters
- confidence: Float 0-1 indicating parsing confidence
- reasoning: Brief explanation of your interpretation

JSON response:"""

        # Call Claude for semantic understanding
        response = await self.llm_client.execute_simple(prompt, max_tokens=500)

        return json.loads(response)

    def _validate_intent(self, intent: dict) -> dict:
        """Validate parsed intent against Skill registry"""

        skill_name = intent.get("skill")
        operation = intent.get("operation")

        if skill_name not in self.registry["skills"]:
            raise ValueError(f"Unknown Skill: {skill_name}")

        skill_meta = self.registry["skills"][skill_name]

        if operation not in skill_meta["capabilities"]:
            raise ValueError(
                f"Operation '{operation}' not supported by {skill_name}. "
                f"Available: {skill_meta['capabilities']}"
            )

        # Add Skill metadata to intent
        intent["skill_metadata"] = skill_meta

        return intent
```

### Intent-based UI Example

```typescript
// React component for Intent-based UI
import React, { useState } from 'react';
import { IntentParser } from './intent-parser';
import { ClaudeSkillWrapper } from './skill-wrapper';

interface IntentUIProps {
  wrapper: ClaudeSkillWrapper;
  parser: IntentParser;
}

export const IntentBasedDocumentUI: React.FC<IntentUIProps> = ({ wrapper, parser }) => {
  const [input, setInput] = useState('');
  const [intent, setIntent] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleInputChange = async (value: string) => {
    setInput(value);

    // Parse intent in real-time
    if (value.length > 10) {
      const parsed = await parser.parse(value);
      setIntent(parsed);
    }
  };

  const handleExecute = async () => {
    if (!intent) return;

    setLoading(true);

    const execution = await wrapper.execute_skill(
      intent.skill,
      intent.operation,
      intent.params,
      input
    );

    setResult(execution);
    setLoading(false);
  };

  return (
    <div className="intent-ui">
      <div className="input-section">
        <textarea
          value={input}
          onChange={(e) => handleInputChange(e.target.value)}
          placeholder="Describe what you want to do... e.g., 'Extract tables from Q3 report and create an Excel summary'"
          rows={4}
        />
      </div>

      {intent && (
        <div className="intent-preview">
          <h3>Interpreted Intent</h3>
          <div className="intent-details">
            <span className="badge">{intent.skill}</span>
            <span className="badge">{intent.operation}</span>
            <span className="confidence">
              {(intent.confidence * 100).toFixed(0)}% confidence
            </span>
          </div>

          <div className="intent-params">
            <pre>{JSON.stringify(intent.params, null, 2)}</pre>
          </div>

          <button
            onClick={handleExecute}
            disabled={loading || intent.confidence < 0.7}
          >
            {loading ? 'Executing...' : 'Execute'}
          </button>
        </div>
      )}

      {result && (
        <div className="result-section">
          <h3>Result</h3>
          {result.success ? (
            <div className="success">
              <pre>{JSON.stringify(result.result, null, 2)}</pre>
              <div className="metadata">
                <span>Tokens: {result.metadata.tokens_used}</span>
                <span>Latency: {result.metadata.latency_ms}ms</span>
                <span>Instance: {result.metadata.instance_id}</span>
              </div>
            </div>
          ) : (
            <div className="error">
              Error: {result.error}
            </div>
          )}
        </div>
      )}
    </div>
  );
};
```

### Advanced: Multi-step Intent Chains

```python
class IntentChain:
    """
    Handle complex multi-step operations as intent chains
    Example: "Extract tables from PDF, create Excel summary, and email report"
    """

    def __init__(self, wrapper: ClaudeSkillWrapper, parser: IntentParser):
        self.wrapper = wrapper
        self.parser = parser

    async def execute_chain(self, user_input: str) -> list[dict]:
        """
        Parse complex input into chain of intents and execute sequentially
        """

        # Parse into multiple intents
        intents = await self._parse_chain(user_input)

        results = []
        context = {}

        for i, intent in enumerate(intents):
            # Execute intent with accumulated context
            result = await self.wrapper.execute_skill(
                skill_name=intent["skill"],
                operation=intent["operation"],
                params=self._merge_context(intent["params"], context),
                context=user_input
            )

            results.append(result)

            # Update context for next intent
            context[f"step_{i}_output"] = result.get("result", {}).get("output")

            # Early exit on failure
            if not result.get("success"):
                break

        return results

    async def _parse_chain(self, user_input: str) -> list[dict]:
        """Break complex input into ordered intent chain"""

        prompt = f"""Parse this complex request into an ordered chain of operations.

User Request: {user_input}

Break this into a sequence of steps, where each step is an intent with:
- operation: The operation to perform
- skill: The Skill to use
- params: Parameters for this step
- dependencies: List of previous step indices this depends on

Return JSON array of intents.

JSON response:"""

        response = await self.parser.llm_client.execute_simple(prompt, max_tokens=1000)
        return json.loads(response)

    def _merge_context(self, params: dict, context: dict) -> dict:
        """Merge context from previous steps into params"""
        merged = params.copy()

        # Replace context references like {{step_0_output}}
        for key, value in merged.items():
            if isinstance(value, str) and value.startswith("{{"):
                context_key = value.strip("{}")
                if context_key in context:
                    merged[key] = context[context_key]

        return merged
```

---

## Implementation Guide

### Step 1: Set Up Skill Registry

```bash
# Create registry from existing Skills
cd /home/user/claude-skills
python scripts/build_registry.py --output registry.json
```

```python
# scripts/build_registry.py
import json
import os
from pathlib import Path

def build_registry(skills_path: str) -> dict:
    """Scan Skills directory and build metadata registry"""

    registry = {"skills": {}}

    for skill_dir in Path(skills_path).glob("*/"):
        if skill_dir.is_dir() and (skill_dir / "SKILL.md").exists():
            skill_name = skill_dir.name
            skill_meta = parse_skill_metadata(skill_dir / "SKILL.md")
            registry["skills"][skill_name] = skill_meta

    return registry

def parse_skill_metadata(skill_file: Path) -> dict:
    """Extract metadata from SKILL.md frontmatter"""

    with open(skill_file) as f:
        content = f.read()

    # Parse frontmatter (simplified)
    lines = content.split("\n")
    metadata = {
        "name": "",
        "description": "",
        "capabilities": [],
        "inputFormats": [],
        "outputFormats": [],
        "estimatedTokens": 5000,
        "averageLatency": "3.0s",
        "dependencies": []
    }

    # Extract from content (adjust based on actual format)
    # This is a placeholder - implement actual parsing

    return metadata

if __name__ == "__main__":
    import sys
    skills_path = sys.argv[1] if len(sys.argv) > 1 else "mnt/skills/public"
    output_file = sys.argv[2] if len(sys.argv) > 2 else "registry.json"

    registry = build_registry(skills_path)

    with open(output_file, "w") as f:
        json.dump(registry, f, indent=2)

    print(f"Registry built: {len(registry['skills'])} Skills")
```

### Step 2: Configure Federatora.ai Integration

```yaml
# config/federatora.yaml
federatora:
  instances:
    - id: claude-us-west-1
      endpoint: https://api.anthropic.com/v1
      api_key: ${ANTHROPIC_API_KEY_WEST}
      max_tokens: 200000
      region: us-west-1

    - id: claude-us-east-1
      endpoint: https://api.anthropic.com/v1
      api_key: ${ANTHROPIC_API_KEY_EAST}
      max_tokens: 200000
      region: us-east-1

  load_balancing:
    strategy: least_loaded  # Options: round_robin, least_loaded, skill_affinity
    health_check_interval: 30s
    retry_attempts: 3
    retry_backoff: exponential

  skills:
    path: /home/user/claude-skills/mnt/skills/public
    registry: /home/user/claude-skills/registry.json
    cache_ttl: 3600

  telemetry:
    enabled: true
    backend: prometheus
    endpoint: http://localhost:9090
```

### Step 3: Initialize Wrapper

```python
# main.py
import asyncio
import yaml
from skill_wrapper import ClaudeSkillWrapper
from intent_parser import IntentParser

async def main():
    # Load configuration
    with open("config/federatora.yaml") as f:
        config = yaml.safe_load(f)

    # Initialize wrapper
    wrapper = ClaudeSkillWrapper(config)

    # Initialize intent parser
    parser = IntentParser(wrapper.skill_loader.registry)

    # Example usage
    user_request = "Extract all tables from Q3_report.pdf and create an Excel summary"

    # Parse intent
    intent = await parser.parse(user_request)
    print(f"Parsed intent: {intent}")

    # Execute
    result = await wrapper.execute_skill(
        skill_name=intent["skill"],
        operation=intent["operation"],
        params=intent["params"],
        context=user_request
    )

    print(f"Result: {result}")

if __name__ == "__main__":
    asyncio.run(main())
```

### Step 4: Deploy Intent-based UI

```bash
# Install dependencies
npm install react react-dom axios

# Build UI
cd ui/
npm run build

# Deploy
docker build -t federatora-intent-ui .
docker run -p 3000:3000 federatora-intent-ui
```

---

## Code Examples

### Example 1: PDF Table Extraction with Intent

```python
# User: "Extract all financial tables from Q3 report"

async def extract_tables_example():
    wrapper = ClaudeSkillWrapper(config)
    parser = IntentParser(wrapper.skill_loader.registry)

    # Parse natural language
    intent = await parser.parse(
        "Extract all financial tables from Q3 report",
        context={"files": ["Q3_report.pdf"]}
    )

    # Execute
    result = await wrapper.execute_skill(
        skill_name="pdf",
        operation="extract",
        params={
            "file": "Q3_report.pdf",
            "extract_type": "tables",
            "filter": "financial"
        },
        context="Extract all financial tables from Q3 report"
    )

    if result["success"]:
        tables = result["result"]["output"]["tables"]
        print(f"Extracted {len(tables)} tables")
        for i, table in enumerate(tables):
            print(f"\nTable {i+1}:")
            print(table["data"])
```

### Example 2: Multi-step Document Processing

```python
async def multi_step_example():
    chain = IntentChain(wrapper, parser)

    # Complex request
    results = await chain.execute_chain(
        "Extract revenue data from Q3_report.pdf, "
        "create an Excel chart comparing Q2 vs Q3, "
        "and generate a PowerPoint slide summarizing the results"
    )

    for i, result in enumerate(results):
        print(f"Step {i+1}: {'✓' if result['success'] else '✗'}")
        print(f"  Latency: {result['metadata']['latency_ms']}ms")
        print(f"  Tokens: {result['metadata']['tokens_used']}")
```

### Example 3: Streaming Large Operations

```python
async def streaming_example():
    wrapper = ClaudeSkillWrapper(config)

    print("Processing large document...")

    async for update in wrapper.execute_skill_streaming(
        skill_name="pdf",
        operation="ocr",
        params={
            "file": "scanned_document.pdf",
            "pages": "all",
            "language": "eng"
        }
    ):
        if update["type"] == "progress":
            print(f"Progress: {update['content']}", end="", flush=True)
        elif update["type"] == "complete":
            print(f"\n\nComplete! Result: {update['result']}")
```

### Example 4: Custom Skill Integration

```python
# Add custom Skill to registry
async def register_custom_skill():
    registry = {
        "skills": {
            "video": {
                "name": "Video Processing",
                "description": "Extract frames, transcribe audio, generate summaries",
                "capabilities": ["extract_frames", "transcribe", "summarize"],
                "inputFormats": [".mp4", ".avi", ".mov"],
                "outputFormats": [".png", ".txt", ".srt"],
                "estimatedTokens": 15000,
                "averageLatency": "45.0s",
                "dependencies": ["ffmpeg", "whisper", "opencv"]
            }
        }
    }

    # Save to registry
    with open("registry.json", "w") as f:
        json.dump(registry, f, indent=2)

    # Now can use with Intent UI
    result = await wrapper.execute_skill(
        skill_name="video",
        operation="transcribe",
        params={"file": "meeting.mp4"},
        context="Transcribe the quarterly meeting video"
    )
```

---

## Best Practices

### 1. Token Optimization

- **Load only relevant documentation sections** into prompts
- **Use Skill metadata registry** instead of full Skill content
- **Cache frequently used Skills** with appropriate TTL
- **Stream large operations** to provide progress feedback
- **Batch similar operations** when possible

### 2. Error Handling

- **Always validate** Skill outputs before returning to user
- **Implement retry logic** with exponential backoff
- **Provide fallback instances** in Federatora config
- **Log all errors** with full context for debugging
- **Graceful degradation** when Skills are unavailable

### 3. Performance

- **Use async/await** throughout for I/O-bound operations
- **Route heavy operations** to dedicated instances
- **Monitor resource usage** and adjust routing accordingly
- **Cache intermediate results** for multi-step chains
- **Lazy load** Skill content only when needed

### 4. Security

- **Validate all file paths** before operations
- **Sanitize user input** before LLM processing
- **Use environment variables** for API keys
- **Implement rate limiting** per user/instance
- **Audit all operations** for compliance

### 5. Observability

- **Log all intent parsing** decisions with confidence scores
- **Track token usage** per Skill and operation
- **Monitor latency** across instances
- **Collect user feedback** on intent accuracy
- **Export metrics** to monitoring system (Prometheus, Datadog)

---

## Troubleshooting

### Issue: Intent Parser Low Confidence

**Symptoms:** Parser returns confidence < 0.7

**Solutions:**
1. Add more context to user input
2. Provide file format explicitly
3. Use more specific operation verbs
4. Check Skill registry for capability mismatches

### Issue: High Latency

**Symptoms:** Operations taking > 10s

**Solutions:**
1. Check instance load balancing
2. Reduce prompt size (filter documentation)
3. Use streaming for large operations
4. Cache Skill content more aggressively
5. Consider regional routing

### Issue: Skill Not Found

**Symptoms:** `ValueError: No Skill found for operation`

**Solutions:**
1. Verify Skill registry is up-to-date
2. Check file format in intent
3. Review capability mappings
4. Add custom Skill if needed

### Issue: Validation Failures

**Symptoms:** Results fail validation checks

**Solutions:**
1. Review Skill documentation for requirements
2. Check output format expectations
3. Verify file integrity after operations
4. Add more specific validation rules
5. Review prompt instructions for clarity

### Issue: Federation Routing Errors

**Symptoms:** Requests fail to route to instances

**Solutions:**
1. Verify Federatora config is correct
2. Check API keys and endpoints
3. Review health check logs
4. Ensure instances have capacity
5. Check network connectivity

---

## Conclusion

This integration architecture provides:

- **Lightweight coupling** between Claude Skills and Federatora.ai vNext
- **Intent-driven user experience** with natural language input
- **Efficient resource utilization** through smart routing and caching
- **Extensibility** for custom Skills and operations
- **Full observability** with telemetry and logging

### Next Steps

1. **Implement registry builder** for your Skill collection
2. **Configure Federatora instances** per your infrastructure
3. **Deploy intent parser** with your LLM backend
4. **Build Intent-based UI** for your use case
5. **Monitor and optimize** based on usage patterns

### Additional Resources

- [Claude Skills Repository](https://github.com/ntuee10/claude-skills)
- [Claude API Documentation](https://docs.anthropic.com/)
- [F8Next Federatora.ai vNext Documentation](#) (add link)
- [Intent-based UI Design Patterns](#) (add link)

---

**Questions or feedback?** Open an issue or contribute to the repository.

**Version History:**
- v1.0 (2025-11-14): Initial release
