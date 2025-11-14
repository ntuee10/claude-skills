#!/usr/bin/env python3
"""
Build Skill Registry from claude-skills directory

This script scans the Skills directory and creates a lightweight metadata
registry for efficient Skill loading and routing.

Usage:
    python build_registry.py [--skills-path PATH] [--output FILE]
"""

import json
import os
import re
from pathlib import Path
from typing import Dict, List
import argparse


def parse_frontmatter(content: str) -> Dict[str, str]:
    """Extract frontmatter from SKILL.md"""
    frontmatter = {}

    # Look for frontmatter between --- markers
    if content.startswith('---'):
        parts = content.split('---', 2)
        if len(parts) >= 2:
            fm_content = parts[1].strip()
            for line in fm_content.split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    frontmatter[key.strip()] = value.strip()

    return frontmatter


def extract_capabilities(content: str) -> List[str]:
    """Extract capabilities from Skill documentation"""
    capabilities = []

    # Look for common capability patterns
    patterns = [
        r'(?:can|able to|supports?)\s+(\w+(?:\s+\w+)*)',
        r'##\s+(\w+(?:\s+\w+)*)\s+Workflow',
        r'\*\*(\w+(?:\s+\w+)*)\*\*\s*-',
    ]

    for pattern in patterns:
        matches = re.finditer(pattern, content, re.IGNORECASE)
        for match in matches:
            cap = match.group(1).lower().strip()
            if cap and cap not in capabilities:
                capabilities.append(cap)

    # Common operations
    common_ops = ['create', 'edit', 'extract', 'merge', 'split', 'convert']
    for op in common_ops:
        if op in content.lower() and op not in capabilities:
            capabilities.append(op)

    return capabilities


def extract_file_formats(content: str, format_type: str = 'input') -> List[str]:
    """Extract supported file formats"""
    formats = []

    # Look for file extensions
    ext_pattern = r'\.(pdf|docx?|xlsx?|pptx?|txt|md|html|csv|json|png|jpg|jpeg)'
    matches = re.finditer(ext_pattern, content, re.IGNORECASE)

    for match in matches:
        ext = f".{match.group(1).lower()}"
        if ext not in formats:
            formats.append(ext)

    return formats


def extract_dependencies(skill_path: Path) -> List[str]:
    """Extract Python/Node dependencies from Skill scripts"""
    dependencies = set()

    # Check Python scripts
    for py_file in skill_path.rglob("*.py"):
        try:
            with open(py_file) as f:
                content = f.read()
                # Extract import statements
                imports = re.findall(r'^(?:import|from)\s+([\w.]+)', content, re.MULTILINE)
                for imp in imports:
                    # Only include non-standard library packages
                    if imp not in ['os', 'sys', 're', 'json', 'time', 'typing', 'pathlib']:
                        dependencies.add(imp.split('.')[0])
        except Exception:
            pass

    # Check for package.json
    package_json = skill_path / "package.json"
    if package_json.exists():
        try:
            with open(package_json) as f:
                pkg = json.load(f)
                if "dependencies" in pkg:
                    dependencies.update(pkg["dependencies"].keys())
        except Exception:
            pass

    return sorted(list(dependencies))


def estimate_tokens(content: str) -> int:
    """Estimate token count for Skill documentation"""
    # Rough estimate: 4 chars per token
    return len(content) // 4


def parse_skill_metadata(skill_path: Path) -> Dict:
    """Extract comprehensive metadata from a Skill"""

    skill_file = skill_path / "SKILL.md"
    if not skill_file.exists():
        return None

    with open(skill_file) as f:
        content = f.read()

    frontmatter = parse_frontmatter(content)

    metadata = {
        "name": frontmatter.get("name", skill_path.name.upper()),
        "description": frontmatter.get("description", ""),
        "capabilities": extract_capabilities(content),
        "inputFormats": extract_file_formats(content, "input"),
        "outputFormats": extract_file_formats(content, "output"),
        "estimatedTokens": estimate_tokens(content),
        "averageLatency": "3.0s",  # Placeholder - update based on actual metrics
        "dependencies": extract_dependencies(skill_path),
        "version": frontmatter.get("version", "1.0"),
        "path": str(skill_path.relative_to(skill_path.parent.parent))
    }

    # If no description in frontmatter, extract from content
    if not metadata["description"]:
        # Look for first paragraph after title
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if line.strip() and not line.startswith('#') and not line.startswith('---'):
                metadata["description"] = line.strip()
                break

    return metadata


def build_registry(skills_path: str, verbose: bool = False) -> Dict:
    """Scan Skills directory and build metadata registry"""

    skills_root = Path(skills_path)
    if not skills_root.exists():
        raise ValueError(f"Skills path does not exist: {skills_path}")

    registry = {
        "version": "1.0",
        "generated": "",  # Will be set when saving
        "skills_path": str(skills_root.absolute()),
        "skills": {}
    }

    # Scan for Skill directories
    for skill_dir in skills_root.iterdir():
        if skill_dir.is_dir():
            skill_file = skill_dir / "SKILL.md"
            if skill_file.exists():
                if verbose:
                    print(f"Processing: {skill_dir.name}")

                metadata = parse_skill_metadata(skill_dir)
                if metadata:
                    registry["skills"][skill_dir.name] = metadata
                    if verbose:
                        print(f"  - {metadata['name']}: {len(metadata['capabilities'])} capabilities")

    return registry


def main():
    parser = argparse.ArgumentParser(
        description="Build Skill registry from claude-skills directory"
    )
    parser.add_argument(
        '--skills-path',
        default='mnt/skills/public',
        help='Path to Skills directory (default: mnt/skills/public)'
    )
    parser.add_argument(
        '--output',
        default='registry.json',
        help='Output file path (default: registry.json)'
    )
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Verbose output'
    )
    parser.add_argument(
        '--pretty',
        action='store_true',
        help='Pretty-print JSON output'
    )

    args = parser.parse_args()

    try:
        print(f"Building registry from: {args.skills_path}")
        registry = build_registry(args.skills_path, verbose=args.verbose)

        # Add generation timestamp
        from datetime import datetime
        registry["generated"] = datetime.utcnow().isoformat() + "Z"

        # Save registry
        with open(args.output, 'w') as f:
            if args.pretty:
                json.dump(registry, f, indent=2)
            else:
                json.dump(registry, f)

        print(f"\n✓ Registry built successfully: {args.output}")
        print(f"  - {len(registry['skills'])} Skills registered")

        if args.verbose:
            print("\nSkills:")
            for name, meta in registry['skills'].items():
                print(f"  - {name}: {meta['name']}")
                print(f"    Capabilities: {', '.join(meta['capabilities'][:5])}")
                print(f"    Formats: {', '.join(meta['inputFormats'][:3])}")
                print(f"    Tokens: ~{meta['estimatedTokens']:,}")

    except Exception as e:
        print(f"Error: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
