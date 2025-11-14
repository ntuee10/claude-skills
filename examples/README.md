# Federatora.ai Integration Examples

This directory contains practical examples demonstrating the Claude Skills integration with F8Next Federatora.ai vNext.

## Quick Start

### 1. Build the Skill Registry

```bash
# From the repository root
python scripts/build_registry.py --verbose --pretty
```

This will scan the Skills directory and create `registry.json`.

### 2. Configure Federatora

```bash
# Copy example config
cp config/federatora.example.yaml config/federatora.yaml

# Edit with your settings
nano config/federatora.yaml
```

Set your Claude API key:
```bash
export ANTHROPIC_API_KEY='your-api-key-here'
```

### 3. Run Examples

```bash
# Run all examples
python examples/basic_usage.py
```

## Examples Included

### Example 1: Basic Skill Execution
Demonstrates how to:
- Match user intent to appropriate Skill
- Load Skill metadata from registry
- Execute Skill operation

### Example 2: Intent Parsing
Shows how to parse natural language user input into structured intents.

### Example 3: Multi-step Operation Chain
Demonstrates executing dependent operations in sequence:
1. Extract tables from PDF
2. Create Excel with data
3. Generate PowerPoint summary

### Example 4: Load Balancing
Shows how to select optimal Claude instance based on load.

### Example 5: Error Handling
Demonstrates retry logic with exponential backoff.

### Example 6: Streaming
Shows streaming results for large operations.

### Example 7: Registry Usage
Working with the Skill registry for metadata lookup.

## Production Implementation

For production use, you'll need to:

1. **Implement actual Claude API client**
   - Replace `MockClaudeClient` with real Anthropic API calls
   - Use the `anthropic` Python package

2. **Set up Federatora.ai routing**
   - Configure multiple Claude instances
   - Implement load balancing strategy
   - Add health checks

3. **Add authentication & security**
   - Validate file paths
   - Sanitize inputs
   - Rate limiting
   - Audit logging

4. **Deploy monitoring**
   - Set up Prometheus/Datadog
   - Track metrics (latency, tokens, errors)
   - Configure alerts

## File Structure

```
examples/
├── README.md           # This file
├── basic_usage.py      # Runnable examples
└── (more examples)     # Add your custom examples here

scripts/
└── build_registry.py   # Registry builder

config/
└── federatora.example.yaml  # Configuration template
```

## Next Steps

See the main [FEDERATORA_INTEGRATION_GUIDE.md](../FEDERATORA_INTEGRATION_GUIDE.md) for:
- Complete integration architecture
- LLM wrapper implementation
- Intent-based UI framework
- Best practices
- Troubleshooting

## Dependencies

```bash
pip install anthropic pyyaml aiofiles
```

For Intent-based UI:
```bash
npm install react react-dom axios
```

## Support

For issues or questions:
- Review the main integration guide
- Check existing GitHub issues
- Create a new issue with details

## License

Same as parent repository.
