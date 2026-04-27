# Agent Knowledge Hub

Agent 开发生态的知识管理和复用机制。

## 定位

这是一个集中管理 Agent 开发生态知识（规则、工作流、模式、工具）的仓库，提供一键集成能力，让知识能够快速复用到任何项目中。

## 核心特性

- **知识分类**：按类型（rules/workflows/patterns/tools）和通用性（L1/L2/L3）组织
- **一键集成**：通过 CLI 工具快速集成知识到项目
- **版本管理**：每个知识块都有版本号和变更历史
- **依赖声明**：清晰声明知识的依赖关系
- **可测试**：知识块包含测试和验证

## 快速开始

### 安装

```bash
# 克隆仓库
git clone https://github.com/qiao-925/agent-knowledge-hub.git
cd agent-knowledge-hub

# 安装 CLI 工具
pip install -e .
```

### 使用

```bash
# 列出可用知识
agent-kb list

# 搜索知识
agent-kb search "handoff"

# 集成到当前项目
agent-kb integrate handoff --target ./my-project

# 批量集成
agent-kb integrate handoff review agent-workflow --target ./my-project

# 更新已集成的知识
agent-kb update --target ./my-project
```

## 知识分类

### 按类型

- **Rules**: Agent 执行规则（如 agent-workflow、release-gate）
- **Workflows**: 工作流定义（如 handoff、review）
- **Patterns**: 代码模式（如架构模式、设计模式）
- **Tools**: 工具脚本（如 sync-agent-rules、working-memory-boost）
- **Templates**: 项目模板（如 Python 项目模板、Go 项目模板）

### 按通用性

- **L1**: 完全通用（如 agent-workflow、handoff）
- **L2**: 领域通用（如 release-gate、测试策略）
- **L3**: 项目特定（如特定框架的规则）

### 按依赖

- **零依赖**: 单文件可复制
- **轻依赖**: 需要简单配置
- **强依赖**: 需要特定环境

## 项目结构

```
agent-knowledge-hub/
├── knowledge/                  # 知识库
│   ├── rules/                  # 规则模板
│   ├── workflows/              # 工作流模板
│   ├── patterns/               # 代码模式
│   └── tools/                  # 工具脚本
├── integrator/                 # 一键集成工具
│   ├── cli.py                  # 命令行工具
│   ├── templates/              # 项目模板
│   └── configs/                # 预设配置
├── registry/                   # 知识注册表
│   ├── index.json              # 知识索引
│   └── metadata/               # 元数据
├── docs/                       # 文档
└── tests/                      # 测试
```

## 贡献指南

### 添加新知识

1. 在 `knowledge/` 对应目录下创建知识文件
2. 在 `registry/metadata/` 添加元数据
3. 更新 `registry/index.json`
4. 添加测试
5. 提交 PR

### 知识元数据格式

```json
{
  "id": "agent-workflow",
  "name": "Agent Workflow Rule",
  "type": "rule",
  "universality": "L1",
  "dependency": "zero",
  "version": "1.0.0",
  "description": "Agent execution rule for risk-based confirmation",
  "files": ["knowledge/rules/agent-workflow.md"],
  "dependencies": [],
  "tags": ["agent", "workflow", "risk"]
}
```

## 与其他项目的关系

- **agent-nightshift**: Agent 执行框架（保持独立）
- **qiao-skills**: 技能仓库（通用规则迁移到本仓库）
- **repo-atlas**: 具体工具（handoff/review 工作流迁移到本仓库）

## 许可证

MIT License
