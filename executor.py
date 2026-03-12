#!/usr/bin/env python3
"""
Dev Pipeline 执行器

强制约束流程执行，确保阶段按序进行。
"""

import os
import sys
import json
import shutil
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any

# 配置
DEFAULT_CONFIG = {
    "stages": [
        {
            "name": "stage_01_prd_analysis",
            "description": "PRD分析",
            "input_contract": {"required_files": ["user_requirements.md"]},
            "output_contract": {
                "required_files": ["prd.md", "prd_analysis.json"],
                "validation_rules": [
                    {"name": "prd_has_acceptance_criteria", "check": "file_contains", "file": "prd.md", "pattern": "验收标准"}
                ]
            }
        },
        {
            "name": "stage_02_system_design",
            "description": "系统设计",
            "input_contract": {"required_files": ["prd.md"]},
            "output_contract": {
                "required_files": ["system_design.md"],
                "validation_rules": [
                    {"name": "design_has_api", "check": "file_contains", "file": "system_design.md", "pattern": "接口定义"}
                ]
            }
        },
        {
            "name": "stage_03_test_design",
            "description": "测试设计",
            "input_contract": {"required_files": ["system_design.md"]},
            "output_contract": {
                "required_files": ["test_cases.json"],
                "validation_rules": [
                    {"name": "test_coverage", "check": "json_field_min", "file": "test_cases.json", "field": "coverage_rate", "min": 0.9}
                ]
            }
        },
        {
            "name": "stage_04_code_impl",
            "description": "代码实现",
            "input_contract": {"required_files": ["system_design.md", "test_cases.json"]},
            "output_contract": {
                "required_files": ["src/", "tests/"],
                "validation_rules": [
                    {"name": "has_test_code", "check": "dir_not_empty", "dir": "tests"}
                ]
            }
        },
        {
            "name": "stage_05_build_test",
            "description": "构建测试",
            "input_contract": {"required_files": ["src/", "tests/"]},
            "output_contract": {
                "required_files": ["build_report.json", "coverage_report/"],
                "validation_rules": [
                    {"name": "tests_passed", "check": "json_field", "file": "build_report.json", "field": "tests_passed", "value": True},
                    {"name": "coverage_threshold", "check": "json_field_min", "file": "build_report.json", "field": "coverage_rate", "min": 0.9}
                ]
            }
        },
        {
            "name": "stage_06_delivery",
            "description": "交付打包",
            "input_contract": {"required_files": ["prd.md", "system_design.md", "src/", "tests/", "build_report.json"]},
            "output_contract": {
                "required_files": ["delivery_package.tar.gz", "delivery_manifest.json"],
                "validation_rules": []
            }
        }
    ]
}


class PipelineExecutor:
    """Pipeline执行器"""
    
    def __init__(self, workspace: str = ".pipeline"):
        self.workspace = Path(workspace)
        self.state_file = self.workspace / "state.json"
        self.artifacts_dir = self.workspace / "artifacts"
        self.logs_dir = self.workspace / "logs"
        self.config_file = Path("config/pipeline.yaml")
        
        # 加载配置
        self.config = self._load_config()
        self.stage_names = [s["name"] for s in self.config["stages"]]
    
    def _load_config(self) -> Dict:
        """加载配置文件"""
        if self.config_file.exists():
            try:
                import yaml
                with open(self.config_file) as f:
                    return yaml.safe_load(f)
            except Exception:
                pass
        return DEFAULT_CONFIG
    
    def _load_state(self) -> Dict:
        """加载状态文件"""
        if self.state_file.exists():
            with open(self.state_file) as f:
                return json.load(f)
        return {
            "status": "idle",
            "current_stage": None,
            "stages": {},
            "created_at": None,
            "updated_at": None
        }
    
    def _save_state(self, state: Dict):
        """保存状态文件"""
        state["updated_at"] = datetime.now().isoformat()
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.state_file, "w") as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
    
    def _get_stage_config(self, stage_name: str) -> Optional[Dict]:
        """获取阶段配置"""
        for stage in self.config["stages"]:
            if stage["name"] == stage_name:
                return stage
        return None
    
    def _check_file_exists(self, path: str) -> bool:
        """检查文件是否存在"""
        full_path = self.artifacts_dir / path
        return full_path.exists()
    
    def _check_file_contains(self, file: str, pattern: str) -> bool:
        """检查文件是否包含指定内容"""
        full_path = self.artifacts_dir / file
        if not full_path.exists():
            return False
        content = full_path.read_text(encoding="utf-8", errors="ignore")
        return pattern in content
    
    def _check_dir_not_empty(self, dir: str) -> bool:
        """检查目录是否非空"""
        full_path = self.artifacts_dir / dir
        return full_path.exists() and any(full_path.iterdir())
    
    def _check_json_field(self, file: str, field: str, value: Any) -> bool:
        """检查JSON字段值"""
        full_path = self.artifacts_dir / file
        if not full_path.exists():
            return False
        try:
            data = json.loads(full_path.read_text())
            return data.get(field) == value
        except Exception:
            return False
    
    def _check_json_field_min(self, file: str, field: str, min: float) -> bool:
        """检查JSON字段最小值"""
        full_path = self.artifacts_dir / file
        if not full_path.exists():
            return False
        try:
            data = json.loads(full_path.read_text())
            return data.get(field, 0) >= min
        except Exception:
            return False
    
    def _run_validation_rule(self, rule: Dict) -> tuple:
        """执行校验规则"""
        check_type = rule.get("check")
        
        try:
            if check_type == "file_contains":
                result = self._check_file_contains(rule["file"], rule["pattern"])
            elif check_type == "dir_not_empty":
                result = self._check_dir_not_empty(rule["dir"])
            elif check_type == "json_field":
                result = self._check_json_field(rule["file"], rule["field"], rule["value"])
            elif check_type == "json_field_min":
                result = self._check_json_field_min(rule["file"], rule["field"], rule["min"])
            else:
                return False, f"未知校验类型: {check_type}"
            
            return result, None
        except Exception as e:
            return False, str(e)
    
    # ===== 公开命令 =====
    
    def init(self, prd_file: str, workspace: str = None) -> bool:
        """初始化工作区"""
        if workspace:
            self.workspace = Path(workspace)
            self.state_file = self.workspace / "state.json"
            self.artifacts_dir = self.workspace / "artifacts"
            self.logs_dir = self.workspace / "logs"
        
        # 创建目录
        self.workspace.mkdir(parents=True, exist_ok=True)
        self.artifacts_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)
        
        # 复制PRD文件
        prd_path = Path(prd_file)
        if not prd_path.exists():
            print(f"❌ PRD文件不存在: {prd_file}")
            return False
        
        shutil.copy2(prd_path, self.artifacts_dir / "user_requirements.md")
        
        # 初始化状态
        state = self._load_state()
        state["status"] = "initialized"
        state["current_stage"] = "stage_01_prd_analysis"
        state["created_at"] = datetime.now().isoformat()
        self._save_state(state)
        
        # 创建空白的上下文摘要文件
        context_file = self.artifacts_dir / "context_summary.md"
        if not context_file.exists():
            context_file.write_text("# Pipeline 上下文摘要\n\n")
        
        print(f"✅ 工作区初始化完成: {self.workspace.absolute()}")
        print(f"📄 需求文档: {self.artifacts_dir / 'user_requirements.md'}")
        print(f"📝 上下文摘要: {context_file}")
        return True
    
    def status(self) -> bool:
        """查看当前状态"""
        state = self._load_state()
        
        print("\n" + "="*60)
        print("📊 Pipeline 状态")
        print("="*60)
        print(f"状态: {state.get('status', 'idle')}")
        print(f"当前阶段: {state.get('current_stage', '无')}")
        print(f"创建时间: {state.get('created_at', '无')}")
        print(f"更新时间: {state.get('updated_at', '无')}")
        
        print("\n📋 阶段进度:")
        for stage in self.config["stages"]:
            name = stage["name"]
            stage_info = state.get("stages", {}).get(name, {})
            status = stage_info.get("status", "pending")
            
            status_icon = {"completed": "✅", "running": "🔄", "failed": "❌"}.get(status, "⏳")
            desc = stage.get("description", "")
            print(f"  {status_icon} {name}: {desc} ({status})")
        
        # 显示上下文摘要
        context_file = self.artifacts_dir / "context_summary.md"
        if context_file.exists():
            print("\n📝 上下文摘要（最近4行）:")
            lines = context_file.read_text(encoding="utf-8", errors="ignore").splitlines()
            for line in lines[-4:] if len(lines) >= 4 else lines:
                print(f"    {line}")
        else:
            print("\n📝 上下文摘要: 尚未创建")
        
        print("="*60 + "\n")
        return True
    
    def validate(self, stage_name: str) -> bool:
        """验证阶段前置条件"""
        state = self._load_state()
        stage_config = self._get_stage_config(stage_name)
        
        if not stage_config:
            print(f"❌ 无效的阶段名: {stage_name}")
            print(f"   可用阶段: {', '.join(self.stage_names)}")
            return False
        
        print(f"\n🔍 验证阶段 {stage_name} 的前置条件...")
        
        # ✅ 自动显示上下文摘要（解决会话丢失）
        context_file = self.artifacts_dir / "context_summary.md"
        if context_file.exists():
            print("\n📝 上下文摘要（最近3条）:")
            lines = context_file.read_text(encoding="utf-8", errors="ignore").splitlines()
            recent_lines = [l for l in lines[-15:] if l.strip() and not l.startswith("---")]
            for line in recent_lines[:10]:
                print(f"    {line}")
            if len(recent_lines) > 10:
                print(f"    ... 及更多")
            print()
        
        # 1. 检查前置阶段是否完成
        stage_idx = self.stage_names.index(stage_name)
        if stage_idx > 0:
            prev_stage = self.stage_names[stage_idx - 1]
            prev_status = state.get("stages", {}).get(prev_stage, {}).get("status")
            if prev_status != "completed":
                print(f"❌ 前置阶段 {prev_stage} 未完成 (当前状态: {prev_status or '未开始'})")
                print(f"💡 请先完成前置阶段")
                return False
        
        # 2. 检查输入契约
        input_contract = stage_config.get("input_contract", {})
        missing_files = []
        
        for file in input_contract.get("required_files", []):
            if not self._check_file_exists(file):
                missing_files.append(file)
        
        if missing_files:
            print(f"❌ 缺少输入文件:")
            for f in missing_files:
                print(f"   - {self.artifacts_dir / f}")
            return False
        
        print(f"✅ 阶段 {stage_name} 前置条件满足")
        print(f"📂 可以开始执行")
        return True
    
    def commit(self, stage_name: str) -> bool:
        """提交阶段产出，执行校验"""
        state = self._load_state()
        stage_config = self._get_stage_config(stage_name)
        
        if not stage_config:
            print(f"❌ 无效的阶段名: {stage_name}")
            return False
        
        print(f"\n📤 提交阶段 {stage_name} 的产出...")
        
        # 1. 检查输出契约（必需文件）
        output_contract = stage_config.get("output_contract", {})
        missing_files = []
        
        for file in output_contract.get("required_files", []):
            if not self._check_file_exists(file):
                missing_files.append(file)
        
        if missing_files:
            print(f"❌ 缺少输出文件:")
            for f in missing_files:
                print(f"   - {self.artifacts_dir / f}")
            return False
        
        # 2. 执行校验规则
        validation_rules = output_contract.get("validation_rules", [])
        failed_rules = []
        
        for rule in validation_rules:
            passed, error = self._run_validation_rule(rule)
            if not passed:
                failed_rules.append({
                    "name": rule.get("name"),
                    "error": error or "未通过"
                })
        
        if failed_rules:
            print(f"❌ 校验失败:")
            for r in failed_rules:
                print(f"   - {r['name']}: {r['error']}")
            
            # 生成错误报告
            error_report = {
                "stage": stage_name,
                "timestamp": datetime.now().isoformat(),
                "missing_files": missing_files,
                "failed_rules": failed_rules,
                "suggestion": f"请修复上述问题后重新执行 commit --stage {stage_name}"
            }
            with open(self.artifacts_dir / "error_report.json", "w") as f:
                json.dump(error_report, f, indent=2, ensure_ascii=False)
            
            return False
        
        # 3. 更新状态
        state["stages"][stage_name] = {
            "status": "completed",
            "completed_at": datetime.now().isoformat()
        }
        
        # 更新当前阶段
        stage_idx = self.stage_names.index(stage_name)
        if stage_idx < len(self.stage_names) - 1:
            state["current_stage"] = self.stage_names[stage_idx + 1]
        else:
            state["status"] = "completed"
            state["current_stage"] = None
        
        self._save_state(state)
        
        print(f"✅ 阶段 {stage_name} 完成")
        
        # 提示下一阶段
        if state.get("current_stage"):
            print(f"➡️  下一阶段: {state['current_stage']}")
        else:
            print(f"🎉 Pipeline 全部完成！")
        
        # 4. 自动更新上下文摘要和决策记录
        self._update_context_summary(stage_name, state)
        self._update_decision_record(stage_name)
        
        return True
    
    def _update_context_summary(self, stage_name: str, state: Dict):
        """更新上下文摘要"""
        context_file = self.artifacts_dir / "context_summary.md"
        
        if not context_file.exists():
            content = "# Pipeline 上下文摘要\n\n"
        else:
            content = context_file.read_text(encoding="utf-8", errors="ignore")
        
        # 添加新条目
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        entry = f"## {stage_name} 完成 ({timestamp})\n\n"
        
        # 根据阶段添加不同内容
        if stage_name == "stage_01_prd_analysis":
            prd_file = self.artifacts_dir / "prd.md"
            if prd_file.exists():
                lines = prd_file.read_text().splitlines()[:20]
                entry += "**核心需求**:\n" + "\n".join([f"- {l}" for l in lines if l.strip()]) + "\n\n"
        elif stage_name == "stage_02_system_design":
            design_file = self.artifacts_dir / "system_design.md"
            if design_file.exists():
                lines = design_file.read_text().splitlines()[:15]
                entry += "**架构要点**:\n" + "\n".join([f"- {l}" for l in lines if l.strip()]) + "\n\n"
        elif stage_name == "stage_03_test_design":
            test_file = self.artifacts_dir / "test_cases.json"
            if test_file.exists():
                try:
                    data = json.loads(test_file.read_text())
                    entry += f"**测试用例数**: {len(data.get('test_suites', []))}\n"
                    entry += f"**覆盖率目标**: {data.get('coverage_rate', 0)*100:.0f}%\n\n"
                except:
                    pass
        elif stage_name == "stage_04_code_impl":
            src_dir = self.artifacts_dir / "src"
            if src_dir.exists():
                java_files = list(src_dir.rglob("*.java"))
                entry += f"**代码文件**: {len(java_files)} 个Java文件\n\n"
        
        entry += f"---\n\n"
        
        # 追加到文件（最新在最上面）
        content = entry + content
        context_file.write_text(content, encoding="utf-8")
        
        print(f"📝 已更新上下文摘要: {context_file}")
    
    def _update_decision_record(self, stage_name: str):
        """更新决策记录（结构化，便于LLM读取）"""
        decisions_dir = self.artifacts_dir / "decisions"
        decisions_dir.mkdir(exist_ok=True)
        
        decision_file = decisions_dir / f"{stage_name}.json"
        
        # 构建决策数据
        decision_data = {
            "stage": stage_name,
            "completed_at": datetime.now().isoformat(),
            "artifacts": {}
        }
        
        # 根据阶段收集信息
        if stage_name == "stage_01_prd_analysis":
            prd_file = self.artifacts_dir / "prd.md"
            if prd_file.exists():
                decision_data["artifacts"]["prd"] = prd_file.read_text(encoding="utf-8", errors="ignore")[:2000]
        elif stage_name == "stage_02_system_design":
            design_file = self.artifacts_dir / "system_design.md"
            if design_file.exists():
                decision_data["artifacts"]["design"] = design_file.read_text(encoding="utf-8", errors="ignore")[:2000]
        elif stage_name == "stage_03_test_design":
            test_file = self.artifacts_dir / "test_cases.json"
            if test_file.exists():
                decision_data["artifacts"]["test_cases"] = json.loads(test_file.read_text())
        
        # 保存JSON
        with open(decision_file, "w", encoding="utf-8") as f:
            json.dump(decision_data, f, indent=2, ensure_ascii=False)
        
        print(f"📋 已保存决策记录: {decision_file}")
    
    def rollback(self, stage_name: str) -> bool:
        """回滚到指定阶段（清除该阶段及之后的状态）"""
        state = self._load_state()
        
        if stage_name not in self.stage_names:
            print(f"❌ 无效的阶段名: {stage_name}")
            return False
        
        stage_idx = self.stage_names.index(stage_name)
        
        # 清除该阶段及之后的状态
        for i in range(stage_idx, len(self.stage_names)):
            stage = self.stage_names[i]
            if stage in state["stages"]:
                del state["stages"][stage]
        
        state["current_stage"] = stage_name
        state["status"] = "running"
        self._save_state(state)
        
        print(f"✅ 已回滚到阶段 {stage_name}")
        print(f"⚠️  请重新执行该阶段")
        return True


def main():
    parser = argparse.ArgumentParser(description="Dev Pipeline 执行器")
    parser.add_argument("--workspace", default=".pipeline", help="工作目录")
    
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    # init命令
    init_parser = subparsers.add_parser("init", help="初始化工作区")
    init_parser.add_argument("--prd", required=True, help="PRD文件路径")
    init_parser.add_argument("--workspace", help="工作目录")
    
    # status命令
    subparsers.add_parser("status", help="查看状态")
    
    # validate命令
    validate_parser = subparsers.add_parser("validate", help="验证前置条件")
    validate_parser.add_argument("--stage", required=True, help="阶段名称")
    
    # commit命令
    commit_parser = subparsers.add_parser("commit", help="提交阶段产出")
    commit_parser.add_argument("--stage", required=True, help="阶段名称")
    
    # rollback命令
    rollback_parser = subparsers.add_parser("rollback", help="回滚到指定阶段")
    rollback_parser.add_argument("--stage", required=True, help="阶段名称")
    
    args = parser.parse_args()
    
    executor = PipelineExecutor(args.workspace if hasattr(args, 'workspace') and args.workspace != '.pipeline' else args.workspace)
    
    if args.command == "init":
        success = executor.init(args.prd, getattr(args, 'workspace', None))
    elif args.command == "status":
        success = executor.status()
    elif args.command == "validate":
        success = executor.validate(args.stage)
    elif args.command == "commit":
        success = executor.commit(args.stage)
    elif args.command == "rollback":
        success = executor.rollback(args.stage)
    else:
        print(f"❌ 未知命令: {args.command}")
        success = False
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
