# 阶段6: 交付打包

## 任务

打包所有产出，准备交付给用户。

## 输入

- 前面5个阶段的所有产出物

## 输出

### 1. delivery_package.tar.gz

完整的交付包，包含：

```
delivery_package/
├── prd.md                      # PRD文档
├── system_design.md            # 系统设计
├── test_cases.json             # 测试用例
├── src/                        # 源代码
├── tests/                      # 测试代码
├── build_report.json          # 构建报告
├── coverage_report/           # 覆盖率报告
├── context_summary.md         # 上下文摘要
└── README.md                  # 交付说明
```

### 2. delivery_manifest.json

```json
{
  "package_name": "delivery_package.tar.gz",
  "created_at": "2024-01-15T10:30:00",
  "size_bytes": 1234567,
  "checksum_sha256": "...",
  "contents": [
    {"path": "prd.md", "type": "file", "size": 12345},
    {"path": "src/main/java/...", "type": "dir", "size": 0},
    ...
  ],
  "stages_completed": [
    "stage_01_prd_analysis",
    "stage_02_system_design",
    "stage_03_test_design",
    "stage_04_code_impl",
    "stage_05_build_test"
  ]
}
```

### 3. README.md（交付说明）

```markdown
# 交付包说明

## 功能概述
[简要说明实现的功能]

## 使用方法

### 环境要求
- JDK 11+
- Maven 3.6+

### 构建
```bash
mvn clean package
```

### 运行
```bash
java -jar target/xxx.jar
```

### 测试
```bash
mvn test
```

## 配置
配置文件: `src/main/resources/application.yml`

## 技术栈
- 语言: Java 11
- 框架: Spring Boot 2.7
- 数据库: MySQL 8.0

## 注意事项
1. ...
2. ...
```

## 校验规则

- delivery_package.tar.gz 存在且有效
- delivery_manifest.json 存在且内容完整
- README.md 存在且包含"使用方法"章节

## 上下文更新

```markdown
## 交付摘要

**交付物**: delivery_package.tar.gz
**创建时间**: [时间]
**总大小**: [XX MB]

### 包含内容
- PRD: ✅
- 设计: ✅
- 代码: ✅
- 测试: ✅
- 覆盖率: ✅

### 使用说明
见 README.md

### 后续建议
1. [建议1]
2. [建议2]
```