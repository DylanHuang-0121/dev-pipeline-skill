# 阶段5: 构建测试

## 任务

执行构建和自动化测试，确保代码质量。

## 输入

- `artifacts/src/` - 源代码
- `artifacts/tests/` - 测试代码
- `artifacts/context_summary.md` - 上下文摘要

## 输出

### 1. build_report.json

```json
{
  "build_success": true,
  "tests_passed": true,
  "tests_total": 45,
  "tests_failed": 0,
  "coverage_rate": 0.92,
  "build_time_seconds": 120,
  "test_output_file": "test_output.log"
}
```

### 2. coverage_report/ 目录

覆盖率报告文件（如jacoco.xml、index.html等）

### 3. quality_issues.json（可选）

```json
{
  "static_analysis": {
    "critical": [],
    "warning": [],
    "info": []
  },
  "security_scan": {
    "vulnerabilities": []
  }
}
```

## 要求

### Build命令（Java/Maven示例）

```bash
# 清理
mvn clean

# 编译
mvn compile

# 执行测试（生成覆盖率）
mvn test jacoco:report
```

### 构建检查

- [ ] 编译成功（无错误）
- [ ] 所有测试通过
- [ ] 覆盖率 ≥ 90%
- [ ] 静态检查无高危问题
- [ ] 安全扫描无漏洞

### 关键文件

- `target/site/jacoco/jacoco.xml` - 覆盖率报告
- `target/classes/...` - 编译产物
- `target/surefire-reports/` - 测试报告

## 校验规则

- build_report.json 的 `build_success` 必须为 true
- build_report.json 的 `tests_passed` 必须为 true
- build_report.json 的 `coverage_rate` ≥ 0.90
- coverage_report/ 目录必须存在且非空

## 上下文更新

```markdown
## 构建测试摘要

**构建结果**: ✅ 成功
**测试通过**: [XX/XX]
**覆盖率**: [92%]

### 测试统计
- 单元测试: 30
- 集成测试: 15
- 失败: 0

### 覆盖率详情
- 行覆盖: 92%
- 分支覆盖: 85%
- 包覆盖: 100%

### 质量问题
- 严重: 0
- 警告: 0

### 延迟解决的问题
- [ ] 问题1: 延迟原因
```
