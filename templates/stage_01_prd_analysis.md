# 阶段1: PRD分析

## 任务

将用户需求转化为结构化的产品需求文档(PRD)。

## 输入

- `artifacts/user_requirements.md` - 原始需求文档

## 输出

生成以下文件到 `artifacts/`:

### 1. prd.md

结构化PRD文档，包含：

```markdown
# 产品需求文档

## 1. 功能概述
[简述功能目标]

## 2. 用户场景
[描述用户如何使用此功能]

## 3. 功能需求
### 3.1 核心功能
- [ ] 功能点1
- [ ] 功能点2

### 3.2 边界情况
- 场景1: ...
- 场景2: ...

## 4. 非功能需求
- 性能: ...
- 安全: ...
- 兼容性: ...

## 5. 验收标准
- [ ] 标准1: ...
- [ ] 标准2: ...
- [ ] 标准3: ...

## 6. 技术约束
[技术选型、依赖等]
```

### 2. prd_analysis.json

```json
{
  "feature_name": "功能名称",
  "priority": "high/medium/low",
  "complexity": "high/medium/low",
  "acceptance_criteria": [
    "标准1",
    "标准2"
  ],
  "dependencies": [],
  "risks": [],
  "estimated_stages": {
    "design": "2-3天",
    "implementation": "5-7天",
    "testing": "2-3天"
  }
}
```

## 校验规则

- prd.md 必须包含"验收标准"章节
- prd_analysis.json 必须包含至少1个验收标准

## 上下文更新

完成后，更新 `artifacts/context_summary.md`:

```markdown
## PRD分析摘要

**功能**: [功能名称]
**优先级**: [优先级]
**复杂度**: [复杂度]

### 核心需求
1. ...
2. ...

### 关键决策
- [决策1]: [原因]
- [决策2]: [原因]

### 待解决问题
- [ ] 问题1
- [ ] 问题2
```
