# Dev Pipeline Skill

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**严格流程管理** - 从PRD到代码交付的强制约束流程，确保每个阶段必须完成才能进入下一阶段。

## ✨ 核心特性

- 🔒 **强约束流程** - 必须按顺序执行阶段，无法跳过
- 📝 **上下文恢复** - 自动维护context_summary和decision records，解决长会话丢失
- 🎯 **契约校验** - 每个阶段定义明确的输入输出契约
- 🔄 **断点续跑** - 支持从任意阶段继续执行
- 🌍 **跨语言** - 模板可适配Java/Python/Go等任意语言
- 🤖 **Agent友好** - 专为AI Agent设计，简单调用接口

## 📦 安装

### 方式1: pip安装（推荐）

```bash
cd dev-pipeline-skill
pip install -e .
```

### 方式2: 使用安装脚本

```bash
# 安装到当前项目
python install.py .

# 安装到指定目录
python install.py /path/to/project

# 作为git子模块安装（在git仓库内）
python install.py --as-submodule .
```

### 方式3: 直接复制

```bash
# 复制整个skill目录到你的项目
cp -r dev-pipeline-skill /your/project/.pipeline
```

## 🚀 快速开始

### 1. 准备需求文档

创建 `user_requirements.md`:

```markdown
# 用户登录功能需求

## 功能需求
- 支持用户名密码登录
- 登录失败3次锁定账户
- 支持密码重置

## 非功能需求
- 响应时间 < 2秒
- 支持100并发用户
```

### 2. 初始化工作区

```bash
python -m devpipeline init --prd user_requirements.md
```

### 3. 执行流程

AI Agent按顺序执行：

```bash
# 查看状态
python -m devpipeline status

# 阶段1: PRD分析
python -m devpipeline validate --stage stage_01_prd_analysis
# [Agent读取templates/stage_01_prd_analysis.md]
# [Agent生成 artifacts/prd.md 和 artifacts/prd_analysis.json]
python -m devpipeline commit --stage stage_01_prd_analysis

# 阶段2: 系统设计
python -m devpipeline validate --stage stage_02_system_design
# [Agent生成 artifacts/system_design.md]
python -m devpipeline commit --stage stage_02_system_design

# ... 继续其他阶段
```

## 📁 目录结构

```
your-project/
├── dev-pipeline-skill/           # 本skill（安装后）
│   ├── SKILL.md                  # AgentSkill定义
│   ├── executor.py               # 约束执行器
│   ├── templates/                # 各阶段模板
│   │   ├── stage_01_prd_analysis.md
│   │   ├── stage_02_system_design.md
│   │   ├── stage_03_test_design.md
│   │   ├── stage_04_code_impl.md
│   │   ├── stage_05_build_test.md
│   │   └── stage_06_delivery.md
│   ├── config/pipeline.yaml      # 流程配置
│   └── AGENT_GUIDE.md            # Agent集成指南
│
├── user_requirements.md          # 你的需求文档
└── .pipeline/                    # 工作区（执行时自动创建）
    ├── state.json                # 状态文件
    ├── artifacts/                # 各阶段产出物
    │   ├── prd.md
    │   ├── system_design.md
    │   ├── test_cases.json
    │   ├── src/
    │   ├── tests/
    │   ├── context_summary.md    # 上下文摘要（自动维护）
    │   └── decisions/            # 决策记录（自动生成）
    └── logs/
```

## 🎯 六大阶段

| 阶段 | 输入 | 输出 | 校验 |
|------|------|------|------|
| 1. PRD分析 | user_requirements.md | prd.md, prd_analysis.json | 必须包含"验收标准" |
| 2. 系统设计 | prd.md | system_design.md | 必须包含"接口定义" |
| 3. 测试设计 | system_design.md | test_cases.json | 覆盖率≥90%，异常用例≥30% |
| 4. 代码实现 | system_design.md, test_cases.json | src/, tests/ | tests/非空 |
| 5. 构建测试 | src/, tests/ | build_report.json, coverage_report/ | 构建成功、覆盖率≥90% |
| 6. 交付打包 | 所有artifacts | delivery_package.tar.gz | 所有文件完整 |

## 🔒 强约束机制

### 为什么Agent无法跳过阶段？

1. **validate命令**会检查：
   - 前置阶段是否`completed`
   - 输入文件是否存在
   - 验证失败会阻止Agent执行

2. **commit命令**会检查：
   - 输出文件是否存在
   - 自定义校验规则（如覆盖率）
   - 通过才更新state.json

3. **状态锁**：
   - state.json记录每个阶段状态
   - Agent无法在不通过validate的情况下进入下一阶段

### Agent执行流程

```
Agent: "我要实现这个功能"

→ executor.py validate --stage stage_01
   ├─ ✅ 前置条件满足
   └─ 显示上下文摘要（如果有）

→ Agent执行任务，生成artifacts/

→ executor.py commit --stage stage_01
   ├─ ✅ 校验通过
   ├─ 更新state.json
   ├─ 生成decisions/stage_01.json
   └─ 更新context_summary.md

→ 继续下一阶段...
```

## 📝 上下文恢复（长会话丢失解决方案）

### 问题
AI Agent在长会话中会忘记之前的决策。

### 解决方案

#### 1. context_summary.md（自动维护）

每次`commit`自动追加摘要：
```markdown
## stage_02_system_design 完成 (2024-01-15 10:45)

**架构要点**:
- 采用Spring Boot + MVC架构
- 数据库: MySQL 8.0
- 认证: JWT

---
```

Agent执行`validate`时自动显示：
```
🔍 验证阶段 stage_02_system_design 的前置条件...

📝 上下文摘要（最近3条）:
## stage_01_prd_analysis 完成 (10:30)
- 功能: 用户登录
- 验收标准: 支持密码错误提示
```

#### 2. decisions/ 目录（结构化）

每个阶段生成JSON：
```json
{
  "stage": "stage_02_system_design",
  "completed_at": "2024-01-15T10:45:00",
  "artifacts": {
    "design": "完整的设计文档内容（前2000字符）..."
  }
}
```

Agent可主动读取：`cat artifacts/decisions/stage_01_prd_analysis.json`

## ⚙️ 配置

编辑 `config/pipeline.yaml`:

```yaml
validation:
  coverage_threshold: 0.90     # 覆盖率阈值
  exception_test_ratio: 0.30   # 异常用例≥30%

build:
  type: "java/maven"           # 支持: java/maven, java/gradle, node/npm, python/pytest
  commands:
    - "mvn clean"
    - "mvn test jacoco:report"
  coverage_report_path: "target/site/jacoco/jacoco.xml"
```

## 🔌 集成到各种Agent

### Claude Desktop / Claude Code

```bash
# 安装skill到你的项目
cd /your/project
python /path/to/dev-pipeline-skill/install.py .

# Claude会自动发现SKILL.md并遵循流程
```

### Codex

```bash
pip install dev-pipeline-skill
# Claude Code会识别并自动使用
```

### OpenClaw Agent

```python
# 在脚本中调用
from devpipeline import PipelineExecutor

executor = PipelineExecutor(workspace=".pipeline")
executor.init(prd_file="requirements.md")

# 执行各个阶段...
```

## 📖 详细文档

- `SKILL.md` - AgentSkill完整定义和使用说明
- `AGENT_GUIDE.md` - Agent集成详细指南
- `templates/stage_XX.md` - 各阶段详细任务说明

## 🤝 贡献

欢迎issue和PR！

## 📄 License

MIT
