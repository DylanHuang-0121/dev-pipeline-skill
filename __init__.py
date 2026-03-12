"""
Dev Pipeline Skill - 从PRD到代码交付的严格流程管理

这是一个AgentSkill，供Claude Code等AI Agent使用。

快速开始:
    pip install -e .
    python -m devpipeline init --prd requirements.md
    python -m devpipeline status

或直接使用:
    python executor.py init --prd requirements.md
"""

__version__ = "1.0.0"

from .executor import PipelineExecutor, main

__all__ = ['PipelineExecutor', 'main']
