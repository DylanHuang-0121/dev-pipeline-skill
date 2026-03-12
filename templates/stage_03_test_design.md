# 阶段3: 测试设计

## 任务

根据系统设计编写测试用例，确保功能覆盖完整。

## 输入

- `artifacts/system_design.md` - 系统设计
- `artifacts/context_summary.md` - 上下文摘要

## 输出

### test_cases.json

```json
{
  "feature": "功能名称",
  "coverage_rate": 0.95,
  "test_suites": [
    {
      "name": "用户登录测试",
      "category": "functional",
      "test_cases": [
        {
          "id": "TC001",
          "name": "正常登录",
          "precondition": "用户已注册",
          "steps": [
            "输入正确的用户名",
            "输入正确的密码",
            "点击登录按钮"
          ],
          "expected_result": "登录成功，跳转到首页",
          "priority": "P0"
        },
        {
          "id": "TC002",
          "name": "密码错误登录",
          "precondition": "用户已注册",
          "steps": [
            "输入正确的用户名",
            "输入错误的密码",
            "点击登录按钮"
          ],
          "expected_result": "提示密码错误",
          "priority": "P1"
        }
      ]
    },
    {
      "name": "边界测试",
      "category": "boundary",
      "test_cases": [...]
    },
    {
      "name": "异常测试",
      "category": "exception",
      "test_cases": [...]
    }
  ],
  "coverage_matrix": {
    "login_api": ["TC001", "TC002", "TC003"],
    "register_api": ["TC010", "TC011"]
  }
}
```

## 要求

1. **覆盖类型**:
   - 功能测试: 覆盖所有接口
   - 边界测试: 覆盖边界条件
   - 异常测试: 覆盖异常场景（≥30%）
   
2. **优先级分布**:
   - P0: 核心流程（≥20%）
   - P1: 重要功能（≥40%）
   - P2: 边缘场景

3. **覆盖率要求**: ≥90%

## 校验规则

- 覆盖率必须 ≥ 90%
- 每个接口至少有1个测试用例
- 异常测试用例占比 ≥ 30%

## 上下文更新

```markdown
## 测试设计摘要

**测试用例数**: [总数]
**覆盖率**: [百分比]

### 测试分布
- 功能测试: [数量]
- 边界测试: [数量]
- 异常测试: [数量]

### 重点测试场景
1. [场景1]
2. [场景2]

### 未覆盖场景
- [场景1]: [原因]
```
