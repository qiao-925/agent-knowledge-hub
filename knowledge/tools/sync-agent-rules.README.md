# Universal Agent Rules Sync Tool

跨项目通用的 AI 规则同步工具，从 `docs/agent-rules/` 生成工具特定配置。

## 特性

- **平台无关**：规则内容不依赖任何工具
- **配置驱动**：通过 JSON 配置文件灵活定义规则映射
- **多工具支持**：支持 Cursor (.mdc)、Windsurf (.mdc + workflows) 等
- **一键初始化**：`--init` 快速设置项目配置
- **检查模式**：`--check` 验证配置是否最新
- **跨项目复用**：单个脚本文件，可直接复制到任何项目使用

## 快速开始

### 1. 复制脚本到项目

将 `sync-agent-rules.py` 复制到项目根目录：

```bash
cp agent-rules-sync/sync-agent-rules.py /path/to/your/project/
```

### 2. 初始化配置

```bash
cd /path/to/your/project
python sync-agent-rules.py --init
```

这会创建：
- `.agent-rules-config.json` - 配置文件
- `docs/agent-rules/example-rule.md` - 示例规则文件

### 3. 自定义配置

编辑 `.agent-rules-config.json`：

```json
{
  "source_dir": "docs/agent-rules",
  "targets": {
    "cursor": {
      "enabled": true,
      "output_dir": ".cursor/rules",
      "rules": [
        {
          "source": "agent-workflow.md",
          "target": "agent-workflow.mdc",
          "description": "Agent execution rule",
          "globs": "**/*"
        }
      ]
    },
    "windsurf": {
      "enabled": true,
      "rules_dir": ".windsurf/rules",
      "workflows_dir": ".windsurf/workflows",
      "rules": [...],
      "workflows": [...]
    }
  }
}
```

### 4. 添加规则文件

在 `docs/agent-rules/` 中创建规则文件（纯 Markdown）：

```markdown
# My Rule

## Goal
Describe the goal.

## Principles
1. Principle 1
2. Principle 2
```

### 5. 同步到工具目录

```bash
python sync-agent-rules.py
```

### 6. 检查配置（可选）

```bash
python sync-agent-rules.py --check
```

## 命令选项

```bash
# 初始化项目配置
python sync-agent-rules.py --init

# 同步规则到工具目录
python sync-agent-rules.py

# 检查配置是否最新
python sync-agent-rules.py --check

# 显示当前配置
python sync-agent-rules.py --show-config

# 使用自定义配置文件
python sync-agent-rules.py --config /path/to/config.json
```

## 配置说明

### 顶层配置

```json
{
  "source_dir": "docs/agent-rules",  // 规则源目录
  "targets": { ... }                  // 工具特定配置
}
```

### Cursor 配置

```json
{
  "cursor": {
    "enabled": true,                  // 是否启用
    "output_dir": ".cursor/rules",    // 输出目录
    "rules": [                        // 规则映射
      {
        "source": "agent-workflow.md",    // 源文件（相对于 source_dir）
        "target": "agent-workflow.mdc",   // 目标文件（相对于 output_dir）
        "description": "...",             // frontmatter description
        "globs": "**/*"                   // frontmatter globs
      }
    ]
  }
}
```

### Windsurf 配置

```json
{
  "windsurf": {
    "enabled": true,
    "rules_dir": ".windsurf/rules",       // 规则输出目录
    "workflows_dir": ".windsurf/workflows", // workflows 输出目录
    "rules": [ ... ],                      // 规则映射（同 Cursor）
    "workflows": [                        // workflows 映射
      {
        "source": "handoff.md",
        "target": "handoff.md",
        "description": "...",
        "auto_execution_mode": "0"        // frontmatter auto_execution_mode
      }
    ]
  }
}
```

## 工作流程

```
编辑 docs/agent-rules/*.md
    ↓
运行 python sync-agent-rules.py
    ↓
生成 .cursor/ 和 .windsurf/ 配置
    ↓
AI 工具自动加载并应用规则
```

## 版本控制建议

### 推荐方案

**纳入版本控制**：
- `sync-agent-rules.py` - 同步脚本
- `.agent-rules-config.json` - 配置文件
- `docs/agent-rules/` - 规则源文件

**保持 gitignore**：
- `.cursor/` - 生成的 Cursor 配置
- `.windsurf/` - 生成的 Windsurf 配置

### .gitignore 配置

```gitignore
# AI 工具配置（通过 sync-agent-rules.py 生成）
.cursor/
.windsurf/
```

## 扩展到其他工具

如需支持新工具（如 Claude Code、VS Code Copilot），只需：

1. 在配置文件中添加新的 target
2. 在 `RuleSyncer` 类中添加对应的写入方法
3. 在 `sync()` 方法中调用新方法

示例（添加 Claude Code 支持）：

```python
def write_claude_rule(self, source_path: Path, target_path: Path):
    """写入 Claude Code 规则"""
    content = self.read_source_file(source_path)
    # Claude Code 无需 frontmatter，直接复制
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(content, encoding="utf-8")
    print(f"✓ Generated {target_path}")
```

## 集成到 CI/CD

在 `.github/workflows/` 中添加：

```yaml
- name: Sync agent rules
  run: python sync-agent-rules.py
```

## 常见问题

### Q: 可以同时使用多个工具吗？

A: 可以。在配置文件中启用需要的目标即可。

### Q: 如何禁用某个工具？

A: 在配置文件中将对应的 `enabled` 设为 `false`。

### Q: 可以自定义规则文件的 frontmatter 吗？

A: 可以。修改对应的写入方法（如 `write_cursor_rule`）来自定义 frontmatter 格式。

### Q: 生成的文件需要提交到 git 吗？

A: 不需要。生成的文件应该保持 gitignore，通过脚本在需要时重新生成。

## 示例项目

- CloneX - 完整的集成示例
- repo-atlas - 另一个集成示例

## 许可证

MIT License - 可自由复制、修改、分发。
