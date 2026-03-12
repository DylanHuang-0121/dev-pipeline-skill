# 阶段4: 代码实现

## 任务

根据系统设计和测试用例实现代码。

## 输入

- `artifacts/system_design.md` - 系统设计
- `artifacts/test_cases.json` - 测试用例
- `artifacts/context_summary.md` - 上下文摘要

## 输出

### 1. src/ 目录

实现代码，结构如下：

```
src/
├── main/
│   ├── java/
│   │   └── com/example/
│   │       ├── controller/
│   │       │   └── UserController.java
│   │       ├── service/
│   │       │   └── UserService.java
│   │       ├── repository/
│   │       │   └── UserRepository.java
│   │       └── model/
│   │           └── User.java
│   └── resources/
│       └── application.yml
└── pom.xml 或 build.gradle
```

### 2. tests/ 目录

测试代码，对应测试用例：

```
tests/
├── java/
│   └── com/example/
│       ├── controller/
│       │   └── UserControllerTest.java
│       ├── service/
│       │   └── UserServiceTest.java
│       └── integration/
│           └── LoginIntegrationTest.java
└── resources/
    └── test-application.yml
```

## 要求

1. **代码规范**:
   - 遵循Java命名规范
   - 添加必要的注释
   - 使用有意义的变量名

2. **测试代码**:
   - 测试类命名: `*Test.java`
   - 使用JUnit 5 + Mockito
   - 每个测试方法对应一个测试用例

3. **文件结构**:
   - 按模块组织代码
   - 配置文件放在resources/

## 校验规则

- tests/ 目录不能为空
- 每个Service/Controller至少有对应的测试类

## 上下文更新

```markdown
## 代码实现摘要

**代码语言**: Java
**构建工具**: Maven/Gradle

### 模块结构
- controller: [类列表]
- service: [类列表]
- repository: [类列表]

### 测试覆盖
- 单元测试: [数量]
- 集成测试: [数量]

### 技术债务
- [ ] 待重构: ...
- [ ] 待优化: ...

### 已知问题
- [问题1]: [描述]
```
