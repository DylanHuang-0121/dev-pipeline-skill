# AI Agent 集成指南

本文档供 Claude Code、Codex、OpenClaw 等 AI Agent 参考，快速安装和使用 Dev Pipeline Skill。

## 📦 三种安装方式

### 方式1: pip安装（推荐）

```bash
# 进入skill目录
cd dev-pipeline-skill

# 安装到全局
pip install -e .

# 之后在任何项目中都可以使用
python -m devpipeline --help
```

### 方式2: 使用install.py复制到项目

```bash
# 安装到当前项目
python install.py .

# 安装到指定目录
python install.py /path/to/your/project

# 作为git子模块安装（推荐协作项目）
python install.py --as-submodule .
```

### 方式3: 手动复制

```bash
cp -r dev-pipeline-skill /your/project/.pipeline
```

---

## 🤖 各Agent集成说明

### Claude Desktop / Claude Code

Claude Code会自动检测项目中的 `SKILL.md` 文件。

**安装步骤：**

```bash
# 1. 进入你的项目
cd /your/project

# 2. 安装pipeline skill
python /path/to/dev-pipeline-skill/install.py .

# 3. Claude Code现在会在SKILL.md中看到完整流程
```

**Claude Code如何使用：**

当用户说"帮我实现一个功能"时，Claude Code会：
1. 读取 `SKILL.md`
2. 按照流程执行 `validate` → 生成 → `commit`
3. 自动推进到下一阶段

**无需额外配置**，Claude Code会自动识别和使用。

### Codex (OpenAI)

```bash
# 1. 安装到代理工作区
pip install dev-pipeline-skill

# 2. 在Codex任务中使用
# Codex会从pyproject.toml读取skill信息
```

Codex需要显式调用：
```python
from devpipeline import PipelineExecutor

executor = PipelineExecutor(workspace=".pipeline")
executor.init(prd_file="requirements.md")
success = executor.validate("stage_01_prd_analysis")
# 生成产出物
executor.commit("stage_01_prd_analysis")
```

### OpenClaw Agent

```python
# 方式1: 作为子进程调用
import subprocess

subprocess.run([
    "python", "-m", "devpipeline", 
    "validate", "--stage", "stage_01_prd_analysis"
])

# 方式2: 直接import
from devpipeline import PipelineExecutor

executor = PipelineExecutor()
executor.init(prd_file="requirements.md")
```

---

## 🎯 Agent执行流程（必须遵循）

每个阶段必须**严格**按以下顺序：

### 第1步: 验证前置条件

```bash
python -m devpipeline validate --stage <阶段名>
```

Agent会看到输出：
```
🔍 验证阶段 stage_02_system_design 的前置条件...

📝 上下文摘要（最近3条）:
## stage_01_prd_analysis 完成 (10:30)
- 功能: 用户登录
- 验收标准: 支持密码错误提示

✅ 前置条件满足
📂 可以开始执行
```

**如果失败**（返回非0），Agent必须停止并报告错误，不能执行任务。

### 第2步: 执行阶段任务

读取模板文件获取任务说明：
```bash
cat templates/stage_02_system_design.md
```

根据说明生成产出物到 `artifacts/` 目录。

**关键点：**
- 必须生成所有必需文件（见output_contract）
- 必须满足所有校验规则
- 必须更新 `context_summary.md` 记录关键信息

### 第3步: 提交阶段

```bash
python -m devpipeline commit --stage <阶段名>
```

**如果成功**（返回0）：
- 状态更新
- 进入下一阶段
- 自动生成decision记录

**如果失败**（返回非0）：
- 查看 `artifacts/error_report.json`
- 修复问题
- 重新`commit`

---

## 📋 上下文恢复机制

### 问题
AI Agent在长会话中可能会忘记之前的决策。

### 解决方案

#### 1. validate自动显示摘要

Agent不需要主动读取，每次`validate`都会自动打印最近3条完成记录。

#### 2. 读取decisions目录

Agent可以主动查询结构化决策：

```bash
# 查看阶段1的决策
cat artifacts/decisions/stage_01_prd_analysis.json | jq .
```

#### 3. 查看状态

```bash
python -m devpipeline status
```

输出包括：
- 各阶段状态
- 最近上下文摘要
- 当前阶段

---

## 🛠️ 自定义配置

### 修改pipeline.yaml

```yaml
validation:
  coverage_threshold: 0.95      # 提高覆盖率要求到95%

build:
  type: "java/gradle"           # 改用Gradle
  commands:
    - "gradle clean"
    - "gradle build jacocoTestReport"
```

### 添加自定义阶段

1. 创建 `templates/stage_XX_custom.md`
2. 在 `config/pipeline.yaml` 添加阶段配置
3. 在 `executor.py` 添加校验规则

---

## 🐛 故障排除

### 问题: validate失败，提示前置阶段未完成

**原因**: 上阶段未成功commit或状态文件错误。

**解决**:
```bash
python -m devpipeline status  # 查看状态
# 如果卡在某个阶段，修复后重新commit
# 或回滚
python -m devpipeline rollback --stage stage_XX
```

### 问题: commit失败，提示文件缺失

**原因**: 未生成所有必需文件。

**解决**:
1. 查看模板要求
2. 生成缺失文件
3. 重新commit

### 问题: 长会话忘记上下文

**原因**: 没有维护context_summary。

**解决**:
- 每个阶段完成后，自动会更新
- 可以手动查看 `artifacts/decisions/` 目录

---

## 📞 支持

- 运行 `python -m devpipeline status` 查看详细状态
- 查看 `logs/` 目录下的日志
- 查看 `artifacts/error_report.json` 错误详情

祝编码愉快！🎉
