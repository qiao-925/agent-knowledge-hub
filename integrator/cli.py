#!/usr/bin/env python3
"""
Agent Knowledge Hub CLI

一键集成知识到项目的命令行工具。
"""

import os
import sys
import json
import shutil
import argparse
from pathlib import Path
from typing import List, Dict


class KnowledgeHub:
    """知识仓库管理器"""

    def __init__(self, hub_path: Path = None):
        self.hub_path = hub_path or Path(__file__).parent.parent
        self.registry_path = self.hub_path / "registry" / "index.json"
        self.knowledge_path = self.hub_path / "knowledge"
        self.registry = self._load_registry()

    def _load_registry(self) -> dict:
        """加载知识注册表"""
        if not self.registry_path.exists():
            raise FileNotFoundError(f"Registry not found: {self.registry_path}")
        with open(self.registry_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def list_knowledge(self, category: str = None) -> List[Dict]:
        """列出知识"""
        all_knowledge = []
        for cat, items in self.registry["knowledge"].items():
            if category and cat != category:
                continue
            all_knowledge.extend(items)
        return all_knowledge

    def search_knowledge(self, query: str) -> List[Dict]:
        """搜索知识"""
        query = query.lower()
        results = []
        for cat, items in self.registry["knowledge"].items():
            for item in items:
                if query in item["id"].lower() or query in item["name"].lower():
                    results.append(item)
        return results

    def get_knowledge_path(self, knowledge_id: str) -> Path:
        """获取知识文件路径"""
        for cat, items in self.registry["knowledge"].items():
            for item in items:
                if item["id"] == knowledge_id:
                    return self.hub_path / item["path"]
        raise FileNotFoundError(f"Knowledge not found: {knowledge_id}")

    def integrate(self, knowledge_ids: List[str], target_path: Path, mode: str = "copy"):
        """集成知识到目标项目"""
        target_path = Path(target_path)
        if not target_path.exists():
            raise FileNotFoundError(f"Target path not found: {target_path}")

        integrated = []
        for kid in knowledge_ids:
            source_path = self.get_knowledge_path(kid)
            item_info = self._get_knowledge_info(kid)

            if mode == "copy":
                dest_path = target_path / source_path.name
                shutil.copy2(source_path, dest_path)
                print(f"✓ Copied {kid} to {dest_path}")
            elif mode == "link":
                dest_path = target_path / source_path.name
                if dest_path.exists():
                    dest_path.unlink()
                dest_path.symlink_to(source_path)
                print(f"✓ Linked {kid} to {dest_path}")
            else:
                raise ValueError(f"Unknown mode: {mode}")

            integrated.append(kid)

        # 生成集成记录
        self._write_integration_record(target_path, integrated, mode)
        print(f"\n✓ Integrated {len(integrated)} knowledge items to {target_path}")

    def _get_knowledge_info(self, knowledge_id: str) -> Dict:
        """获取知识信息"""
        for cat, items in self.registry["knowledge"].items():
            for item in items:
                if item["id"] == knowledge_id:
                    return item
        raise FileNotFoundError(f"Knowledge not found: {knowledge_id}")

    def _write_integration_record(self, target_path: Path, knowledge_ids: List[str], mode: str):
        """写入集成记录"""
        record_path = target_path / ".agent-kb-integration.json"
        record = {
            "version": "1.0",
            "integrated_at": "",
            "mode": mode,
            "knowledge_ids": knowledge_ids
        }
        with open(record_path, 'w', encoding='utf-8') as f:
            json.dump(record, f, indent=2, ensure_ascii=False)

    def update(self, target_path: Path):
        """更新已集成的知识"""
        target_path = Path(target_path)
        record_path = target_path / ".agent-kb-integration.json"

        if not record_path.exists():
            print("No integration record found. Use 'integrate' first.")
            return False

        with open(record_path, 'r', encoding='utf-8') as f:
            record = json.load(f)

        mode = record["mode"]
        knowledge_ids = record["knowledge_ids"]

        print(f"Updating {len(knowledge_ids)} knowledge items...")
        self.integrate(knowledge_ids, target_path, mode)
        return True


def main():
    """主入口"""
    parser = argparse.ArgumentParser(
        description="Agent Knowledge Hub CLI"
    )
    parser.add_argument(
        "--hub-path",
        type=str,
        default=None,
        help="Path to knowledge hub (defaults to script directory)"
    )

    subparsers = parser.add_subparsers(dest="command", help="Command")

    # list command
    list_parser = subparsers.add_parser("list", help="List available knowledge")
    list_parser.add_argument(
        "--category",
        type=str,
        choices=["rules", "workflows", "tools", "patterns"],
        help="Filter by category"
    )

    # search command
    search_parser = subparsers.add_parser("search", help="Search knowledge")
    search_parser.add_argument("query", type=str, help="Search query")

    # integrate command
    integrate_parser = subparsers.add_parser("integrate", help="Integrate knowledge to project")
    integrate_parser.add_argument(
        "knowledge_ids",
        nargs="+",
        type=str,
        help="Knowledge IDs to integrate"
    )
    integrate_parser.add_argument(
        "--target",
        type=str,
        required=True,
        help="Target project path"
    )
    integrate_parser.add_argument(
        "--mode",
        type=str,
        choices=["copy", "link"],
        default="copy",
        help="Integration mode (copy or link)"
    )

    # update command
    update_parser = subparsers.add_parser("update", help="Update integrated knowledge")
    update_parser.add_argument(
        "--target",
        type=str,
        required=True,
        help="Target project path"
    )

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    hub = KnowledgeHub(Path(args.hub_path) if args.hub_path else None)

    if args.command == "list":
        items = hub.list_knowledge(args.category)
        print(f"\nAvailable Knowledge ({len(items)} items):\n")
        for item in items:
            print(f"  [{item['id']}] {item['name']}")
            print(f"      Type: {item['universality']} | Dependency: {item['dependency']}")
            print()

    elif args.command == "search":
        items = hub.search_knowledge(args.query)
        print(f"\nSearch Results ({len(items)} items):\n")
        for item in items:
            print(f"  [{item['id']}] {item['name']}")
            print()

    elif args.command == "integrate":
        hub.integrate(args.knowledge_ids, Path(args.target), args.mode)

    elif args.command == "update":
        hub.update(Path(args.target))


if __name__ == "__main__":
    main()
