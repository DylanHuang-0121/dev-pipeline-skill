#!/usr/bin/env python3
"""
Dev Pipeline 主入口
"""

from .executor import PipelineExecutor
import sys

def main():
    """主函数，直接运行python -m devpipeline时调用"""
    if len(sys.argv) < 2:
        print("用法: python -m devpipeline <命令> [参数]")
        print("\n命令:")
        print("  init --prd <文件> [--workspace <目录>]")
        print("  status")
        print("  validate --stage <阶段名>")
        print("  commit --stage <阶段名>")
        print("  rollback --stage <阶段名>")
        return 1
    
    executor = PipelineExecutor()
    args = sys.argv[1:]
    
    if args[0] == "init":
        # 解析参数
        prd_idx = args.index("--prd") if "--prd" in args else -1
        if prd_idx == -1 or prd_idx + 1 >= len(args):
            print("❌ 缺少 --prd 参数")
            return 1
        prd_file = args[prd_idx + 1]
        workspace = "."
        if "--workspace" in args:
            ws_idx = args.index("--workspace")
            if ws_idx + 1 < len(args):
                workspace = args[ws_idx + 1]
        return 0 if executor.init(prd_file, workspace) else 1
    
    elif args[0] == "status":
        return 0 if executor.status() else 1
    
    elif args[0] == "validate":
        if "--stage" not in args:
            print("❌ 缺少 --stage 参数")
            return 1
        stage = args[args.index("--stage") + 1]
        return 0 if executor.validate(stage) else 1
    
    elif args[0] == "commit":
        if "--stage" not in args:
            print("❌ 缺少 --stage 参数")
            return 1
        stage = args[args.index("--stage") + 1]
        return 0 if executor.commit(stage) else 1
    
    elif args[0] == "rollback":
        if "--stage" not in args:
            print("❌ 缺少 --stage 参数")
            return 1
        stage = args[args.index("--stage") + 1]
        return 0 if executor.rollback(stage) else 1
    
    else:
        print(f"❌ 未知命令: {args[0]}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
