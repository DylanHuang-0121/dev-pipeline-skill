# Dev Pipeline

从PRD到代码交付的严格流程管理工具。确保每个阶段必须满足前置条件才能执行。

## 📋 流程阶段

```
1. PRD分析     → artifacts/prd.md
2. 系统设计    → artifacts/system_design.md
3. 测试设计    → artifacts/test_cases.json
4. 代码实现    → artifacts/src/, artifacts/tests/
5. 构建测试    → artifacts/coverage_report/
6. 交付打包    → artifacts/delivery_package.tar.gz
```

## ⚠️ 强制约束

**必须严格按顺序执行！禁止跳过阶段！**

每执行一个阶段，你**必须**：

### Step 1: 验证前置条件

```bash
cd <workspace>
python executor.py validate --stage <阶段名>
```

如果返回非0（失败），**停止执行**，报告错误给用户。

### Step 2: 执行阶段任务

1. 读取 `templates/<阶段名>.md` 获取任务指引
2. 读取 `artifacts/context_summary.md` 获取上下文（如果存在）
3. 执行任务，生成产出物到 `artifacts/`
4. 更新 `artifacts/context_summary.md` 记录关键决策

### Step 3: 提交阶段产物

```bash
python executor.py commit --stage <阶段名>
```

如果返回非0（校验失败），**停止执行**，根据错误信息修复后重试。

## 🚀 使用流程

### 开始新项目

1. 准备需求文档: `user_requirements.md`
2. 初始化工作区:
   ```bash
   python executor.py init --prd user_requirements.md --workspace .pipeline
   ```
3. 从阶段1开始执行

### 继续未完成项目

1. 检查状态:
   ```bash
   python executor.py status
   ```
2. 从pending阶段继续

### 断点续跑

如果会话中断，恢复时：

1. 执行 `python executor.py status` 查看当前状态
2. 读取 `artifacts/context_summary.md` 恢复上下文
3. 继续执行pending阶段

## 📁 目录结构

```
workspace/
├── executor.py              # 执行器（强制约束）
├── config/
│   └── pipeline.yaml        # 流程配置
├── templates/               # 任务模板
│   ├── stage_01_prd_analysis.md
│   ├── stage_02_system_design.md
│   ├── stage_03_test_design.md
│   ├── stage_04_code_impl.md
│   ├── stage_05_build_test.md
│   └── stage_06_delivery.md
└── .pipeline/               # 运行时目录（自动创建）
    ├── state.json           # 状态文件
    ├── artifacts/           # 产出物
    │   ├── context_summary.md   # 上下文摘要（关键！）
    │   ├── prd.md
    │   ├── system_design.md
    │   └── ...
    └── logs/
```

## 🔄 完整示例

```
用户: 帮我实现一个用户登录功能

Agent:
1. 初始化: python executor.py init --prd requirements.md
2. 执行阶段1:
   - python executor.py validate --stage stage_01_prd_analysis → ✅
   - [生成 prd.md, prd_analysis.json]
   - python executor.py commit --stage stage_01_prd_analysis → ✅
3. 执行阶段2:
   - python executor.py validate --stage stage_02_system_design → ✅
   - [生成 system_design.md]
   - python executor.py commit --stage stage_02_system_design → ✅
... 以此类推
```

## 🚫 禁止行为

- ❌ 跳过 `validate` 直接执行
- ❌ 跳过 `commit` 进入下一阶段
- ❌ 忽略校验失败继续执行
- ❌ 在没有prd.md的情况下写代码

## 📝 配置说明

编辑 `config/pipeline.yaml` 可调整：

- 覆盖率阈值（默认90%）
- 安全扫描规则
- 构建命令（支持Maven/Gradle/npm等）
- 自定义校验规则

## 🔧 集成到项目

将此skill目录复制到项目根目录，或通过clawdhub安装：

```bash
clawdhub install dev-pipeline
```
