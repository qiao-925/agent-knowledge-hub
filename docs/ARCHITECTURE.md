# Agent Knowledge Hub Architecture

## 设计目标

1. **知识集中管理**：统一管理 Agent 开发生态的知识
2. **一键集成**：通过 CLI 工具快速集成到项目
3. **版本管理**：每个知识块都有版本号和变更历史
4. **依赖声明**：清晰声明知识的依赖关系
5. **可测试**：知识块包含测试和验证

## 核心组件

### 1. Knowledge（知识库）

存储实际的知识内容，按类型分类：

- **rules/**: Agent 执行规则
- **workflows/**: 工作流定义
- **patterns/**: 代码模式
- **tools/**: 工具脚本
- **templates/**: 项目模板

### 2. Registry（注册表）

知识索引和元数据：

- **index.json**: 全局索引
- **metadata/**: 每个知识块的详细元数据

### 3. Integrator（集成器）

一键集成工具：

- **cli.py**: 命令行工具
- **templates/**: 项目模板
- **configs/**: 预设配置

## 工作流程

### 集成流程

```
用户执行 agent-kb integrate handoff --target ./my-project
    ↓
CLI 读取 registry/index.json
    ↓
查找 handoff 知识块
    ↓
复制/链接知识文件到目标项目
    ↓
生成 .agent-kb-integration.json 记录
    ↓
完成
```

### 更新流程

```
用户执行 agent-kb update --target ./my-project
    ↓
CLI 读取 .agent-kb-integration.json
    ↓
获取已集成的知识列表
    ↓
重新复制/链接知识文件
    ↓
更新集成记录
    ↓
完成
```

## 扩展性

### 添加新知识类型

1. 在 `knowledge/` 创建新目录
2. 在 `registry/index.json` 添加对应分类
3. 更新 CLI 工具（如需要）

### 添加新集成模式

1. 在 `Integrator.integrate()` 添加新模式逻辑
2. 更新命令行参数
3. 更新文档

## 与其他项目的关系

### agent-nightshift

- **保持独立**：继续作为 Agent 执行框架
- **可复用知识**：配置协议、workflow 模板可迁移到 hub

### qiao-skills

- **迁移规则**：通用编码规则迁移到 hub
- **保持技能**：特定技能继续在原仓库

### repo-atlas

- **迁移工作流**：handoff/review 工作流迁移到 hub
- **保持工具**：具体工具功能继续在原仓库

## 未来方向

1. **知识图谱**：建立知识之间的关联
2. **自动推荐**：根据项目特征推荐知识
3. **版本同步**：自动同步上游更新
4. **社区共享**：支持跨团队/跨项目共享
