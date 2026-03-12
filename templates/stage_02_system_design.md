# 阶段2: 系统设计

## 任务

根据PRD设计系统架构和接口定义。

## 输入

- `artifacts/prd.md` - PRD文档
- `artifacts/context_summary.md` - 上下文摘要（如有）

## 输出

### 1. system_design.md

```markdown
# 系统设计文档

## 1. 架构概览
[系统架构图 + 说明]

## 2. 模块设计
### 模块A
- 职责: ...
- 依赖: ...
- 关键类/函数: ...

### 模块B
...

## 3. 数据模型
[数据结构定义]

## 4. 接口定义
### API 1: [接口名称]
- 路径: /api/xxx
- 方法: POST/GET
- 请求参数: ...
- 响应格式: ...
- 异常情况: ...

### API 2: ...
...

## 5. 技术选型
- 语言: Java/Kotlin
- 框架: Spring Boot
- 数据库: MySQL
- 缓存: Redis
...

## 6. 安全设计
- 认证方式: ...
- 权限控制: ...
- 数据加密: ...

## 7. 性能设计
- 性能目标: ...
- 优化策略: ...
```

### 2. data_model.json（可选）

```json
{
  "entities": [
    {
      "name": "User",
      "fields": [
        {"name": "id", "type": "Long", "required": true},
        {"name": "username", "type": "String", "required": true}
      ]
    }
  ]
}
```

## 校验规则

- system_design.md 必须包含"接口定义"章节
- 每个接口必须包含路径、方法、参数、响应

## 上下文更新

更新 `artifacts/context_summary.md`:

```markdown
## 系统设计摘要

**架构模式**: [MVC/微服务/...]
**核心模块**: [模块列表]

### 关键接口
1. [接口名]: [用途]
2. ...

### 技术栈
- 语言: ...
- 框架: ...

### 设计决策
- [决策1]: [原因]
- [决策2]: [原因]

### 遗留问题
- [ ] 问题1
- [ ] 问题2
```
