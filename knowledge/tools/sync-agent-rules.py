#!/usr/bin/env python3
"""
Universal Agent Rules Sync Tool

跨项目通用的 AI 规则同步工具，从 docs/agent-rules/ 生成工具特定配置。
支持 Cursor (.mdc)、Windsurf (.mdc + workflows) 等多种格式。

Usage:
    # 首次初始化项目
    python sync-agent-rules.py --init

    # 同步规则到工具目录
    python sync-agent-rules.py

    # 检查配置是否最新
    python sync-agent-rules.py --check

    # 查看配置
    python sync-agent-rules.py --show-config
"""

import os
import sys
import json
import argparse
from pathlib import Path
from typing import Dict, List, Optional
import tempfile


# 默认配置
DEFAULT_CONFIG = {
    "source_dir": "docs/agent-rules",
    "targets": {
        "cursor": {
            "enabled": True,
            "output_dir": ".cursor/rules",
            "rules": [
                {
                    "source": "agent-workflow.md",
                    "target": "agent-workflow.mdc",
                    "description": "Agent execution rule for risk-based confirmation",
                    "globs": "**/*"
                }
            ]
        },
        "windsurf": {
            "enabled": True,
            "rules_dir": ".windsurf/rules",
            "workflows_dir": ".windsurf/workflows",
            "rules": [
                {
                    "source": "release-gate.md",
                    "target": "clonex-release-gate.mdc",
                    "description": "Release gate rule",
                    "globs": "**/*"
                }
            ],
            "workflows": [
                {
                    "source": "handoff.md",
                    "target": "handoff.md",
                    "description": "调研当前任务并生成 Cursor-executable prompt",
                    "auto_execution_mode": "0"
                },
                {
                    "source": "review.md",
                    "target": "review.md",
                    "description": "Review Cursor-delivered changes",
                    "auto_execution_mode": "0"
                }
            ]
        }
    }
}


class ConfigManager:
    """配置管理器"""

    def __init__(self, config_path: Path = None):
        self.config_path = config_path or Path(".agent-rules-config.json")
        self.config = self._load_config()

    def _load_config(self) -> dict:
        """加载配置文件"""
        if self.config_path.exists():
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return DEFAULT_CONFIG.copy()

    def save_config(self):
        """保存配置文件"""
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)

    def show_config(self):
        """显示当前配置"""
        print(json.dumps(self.config, indent=2, ensure_ascii=False))


class RuleSyncer:
    """规则同步器"""

    def __init__(self, config: dict, project_root: Path = None):
        self.config = config
        self.project_root = project_root or Path.cwd()
        self.source_dir = self.project_root / config["source_dir"]

    def read_source_file(self, filepath: Path) -> str:
        """读取源文件"""
        if not filepath.exists():
            raise FileNotFoundError(f"Source file not found: {filepath}")
        return filepath.read_text(encoding="utf-8")

    def write_cursor_rule(self, source_path: Path, target_path: Path, 
                         description: str, globs: str = "**/*"):
        """写入 Cursor 规则"""
        content = self.read_source_file(source_path)
        frontmatter = f"""---
description: "{description}"
globs: "{globs}"
alwaysApply: true
---

"""
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_text(frontmatter + content, encoding="utf-8")
        print(f"✓ Generated {target_path}")

    def write_windsurf_rule(self, source_path: Path, target_path: Path,
                           description: str, globs: str = "**/*"):
        """写入 Windsurf 规则"""
        content = self.read_source_file(source_path)
        frontmatter = f"""---
description: "{description}"
globs: "{globs}"
alwaysApply: true
---

"""
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_text(frontmatter + content, encoding="utf-8")
        print(f"✓ Generated {target_path}")

    def write_windsurf_workflow(self, source_path: Path, target_path: Path,
                               description: str, auto_execution_mode: str = "0"):
        """写入 Windsurf workflow"""
        content = self.read_source_file(source_path)
        frontmatter = f"""---
auto_execution_mode: {auto_execution_mode}
description: {description}
---
"""
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_text(frontmatter + content, encoding="utf-8")
        print(f"✓ Generated {target_path}")

    def sync(self):
        """同步所有规则"""
        if not self.source_dir.exists():
            print(f"Error: Source directory not found: {self.source_dir}")
            return False

        print(f"Syncing rules from {self.source_dir}...")
        print()

        # Cursor rules
        if self.config["targets"]["cursor"]["enabled"]:
            cursor_config = self.config["targets"]["cursor"]
            output_dir = self.project_root / cursor_config["output_dir"]
            for rule in cursor_config["rules"]:
                source = self.source_dir / rule["source"]
                target = output_dir / rule["target"]
                self.write_cursor_rule(
                    source, target,
                    rule["description"],
                    rule.get("globs", "**/*")
                )

        # Windsurf rules and workflows
        if self.config["targets"]["windsurf"]["enabled"]:
            windsurf_config = self.config["targets"]["windsurf"]
            rules_dir = self.project_root / windsurf_config["rules_dir"]
            workflows_dir = self.project_root / windsurf_config["workflows_dir"]

            for rule in windsurf_config["rules"]:
                source = self.source_dir / rule["source"]
                target = rules_dir / rule["target"]
                self.write_windsurf_rule(
                    source, target,
                    rule["description"],
                    rule.get("globs", "**/*")
                )

            for workflow in windsurf_config["workflows"]:
                source = self.source_dir / workflow["source"]
                target = workflows_dir / workflow["target"]
                self.write_windsurf_workflow(
                    source, target,
                    workflow["description"],
                    workflow.get("auto_execution_mode", "0")
                )

        print()
        print("✓ All rules synced successfully!")
        return True

    def check(self) -> bool:
        """检查配置是否最新"""
        if not self.source_dir.exists():
            print(f"Error: Source directory not found: {self.source_dir}")
            return False

        print("Checking if generated files are up-to-date...")
        print()

        all_up_to_date = True

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_root = Path(temp_dir)
            temp_syncer = RuleSyncer(self.config, temp_root)
            temp_syncer.sync()

            # 比较文件
            for tool in ["cursor", "windsurf"]:
                if not self.config["targets"][tool]["enabled"]:
                    continue

                if tool == "cursor":
                    output_dir = self.config["targets"][tool]["output_dir"]
                else:
                    # windsurf has two directories
                    output_dirs = [
                        self.config["targets"][tool]["rules_dir"],
                        self.config["targets"][tool]["workflows_dir"]
                    ]
                    for output_dir in output_dirs:
                        actual_dir = self.project_root / output_dir
                        temp_dir_path = temp_root / output_dir
                        self._compare_dirs(actual_dir, temp_dir_path, all_up_to_date)
                    continue

                actual_dir = self.project_root / output_dir
                temp_dir_path = temp_root / output_dir
                self._compare_dirs(actual_dir, temp_dir_path, all_up_to_date)

        print()
        if all_up_to_date:
            print("✓ All generated files are up to date")
            return True
        else:
            print("✗ Some generated files are out of date")
            print("Run 'python sync-agent-rules.py' to sync")
            return False

    def _compare_dirs(self, actual_dir: Path, temp_dir: Path, all_up_to_date: List[bool]):
        """比较两个目录的文件"""
        if not actual_dir.exists():
            print(f"✗ {actual_dir} does not exist")
            all_up_to_date[0] = False
            return

        for temp_file in temp_dir.glob("**/*"):
            if temp_file.is_file():
                relative_path = temp_file.relative_to(temp_dir)
                actual_file = actual_dir / relative_path

                if not actual_file.exists():
                    print(f"✗ {actual_file} does not exist")
                    all_up_to_date[0] = False
                elif temp_file.read_text(encoding="utf-8") != actual_file.read_text(encoding="utf-8"):
                    print(f"✗ {actual_file} is out of date")
                    all_up_to_date[0] = False
                else:
                    print(f"✓ {actual_file} is up to date")


def init_project():
    """初始化项目配置"""
    config_path = Path(".agent-rules-config.json")
    source_dir = Path("docs/agent-rules")

    if config_path.exists():
        print("Config file already exists")
        return False

    # 创建配置文件
    config = DEFAULT_CONFIG.copy()
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

    # 创建示例规则目录
    source_dir.mkdir(parents=True, exist_ok=True)
    example_rule = source_dir / "example-rule.md"
    example_rule.write_text("""# Example Rule

This is an example agent rule file.

## Goal

Describe the goal of this rule.

## Principles

1. Principle 1
2. Principle 2
""", encoding="utf-8")

    print("✓ Initialized agent rules configuration")
    print(f"  - Config: {config_path}")
    print(f"  - Source directory: {source_dir}")
    print(f"  - Example rule: {example_rule}")
    print()
    print("Next steps:")
    print("  1. Edit .agent-rules-config.json to customize your rules")
    print("  2. Add your rule files to docs/agent-rules/")
    print("  3. Run 'python sync-agent-rules.py' to generate tool configs")
    return True


def main():
    """主入口"""
    parser = argparse.ArgumentParser(
        description="Universal Agent Rules Sync Tool"
    )
    parser.add_argument(
        "--init",
        action="store_true",
        help="Initialize project configuration"
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check if generated files are up-to-date"
    )
    parser.add_argument(
        "--show-config",
        action="store_true",
        help="Show current configuration"
    )
    parser.add_argument(
        "--project-root",
        type=str,
        default=None,
        help="Project root directory (defaults to config file's directory)"
    )
    parser.add_argument(
        "--config",
        type=str,
        default=".agent-rules-config.json",
        help="Path to config file"
    )

    args = parser.parse_args()

    if args.init:
        success = init_project()
        sys.exit(0 if success else 1)

    config_path = Path(args.config)
    config_manager = ConfigManager(config_path)

    if args.show_config:
        config_manager.show_config()
        sys.exit(0)

    # Determine project root
    if args.project_root:
        project_root = Path(args.project_root)
    else:
        # Use config file's directory as project root
        project_root = config_path.parent

    syncer = RuleSyncer(config_manager.config, project_root)

    if args.check:
        success = syncer.check()
        sys.exit(0 if success else 1)
    else:
        success = syncer.sync()
        sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
