#!/usr/bin/env python3
"""
Dev Pipeline Skill - 安装脚本

将Dev Pipeline Skill安装到目标项目，供AI Agent使用。

支持的安装方式：
1. 本地复制（默认）
2. Git子模块
3. pip安装（需先发布到PyPI）
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path
import argparse


def check_target_dir(target_dir: Path) -> tuple[bool, str]:
    """检查目标目录是否适合安装"""
    if not target_dir.exists():
        return True, "目录不存在，将创建"
    
    # 检查是否已经安装
    if (target_dir / "SKILL.md").exists():
        skill_file = target_dir / "SKILL.md"
        content = skill_file.read_text()
        if "Dev Pipeline" in content:
            return False, "已检测到Dev Pipeline Skill"
    
    # 检查冲突文件
    conflicts = []
    for f in ["executor.py", "config/pipeline.yaml"]:
        if (target_dir / f).exists():
            conflicts.append(f)
    
    if conflicts:
        return False, f"存在冲突文件: {conflicts}"
    
    return True, "可以安装"


def copy_skill(source_dir: Path, target_dir: Path, verbose: bool = False):
    """复制skill文件到目标目录"""
    files_to_copy = [
        "SKILL.md",
        "executor.py",
        "__init__.py",
        "__main__.py",
        "config/pipeline.yaml",
        "templates/",
        "README.md",
        "AGENT_GUIDE.md",
    ]
    
    for file in files_to_copy:
        src = source_dir / file
        dst = target_dir / file
        
        if not src.exists():
            print(f"⚠️  跳过: {file} (源文件不存在)")
            continue
        
        if src.is_dir():
            if dst.exists():
                shutil.rmtree(dst)
            shutil.copytree(src, dst)
            if verbose:
                print(f"📁 复制目录: {file}")
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            if verbose:
                print(f"📄 复制文件: {file}")
    
    print(f"✅ Skill文件已复制到: {target_dir.absolute()}")


def create_gitignore(target_dir: Path):
    """创建.gitignore，忽略运行时目录"""
    gitignore = target_dir / ".gitignore"
    if gitignore.exists():
        content = gitignore.read_text()
    else:
        content = ""
    
    additions = [
        "# Dev Pipeline",
        ".pipeline/",
        "artifacts/",
        "*.log",
        "__pycache__/",
        "*.pyc",
    ]
    
    for line in additions:
        if line not in content:
            content += line + "\n"
    
    gitignore.write_text(content)
    print("✅ 更新.gitignore")


def init_workspace(target_dir: Path, prd_file: str = None):
    """初始化工作区"""
    print("\n" + "="*60)
    print("🚀 初始化Dev Pipeline工作区")
    print("="*60)
    
    # 切换到目标目录
    os.chdir(target_dir)
    
    # 调用executor初始化
    cmd = [sys.executable, "-m", "devpipeline", "init", "--prd", prd_file] if prd_file else None
    
    if cmd:
        print(f"执行: {' '.join(cmd)}")
        result = subprocess.run(cmd)
        return result.returncode == 0
    else:
        print("✅ 安装完成，但未初始化工作区")
        print("💡 使用以下命令初始化:")
        print(f"   python -m devpipeline init --prd <需求文档>")
        return True


def print_next_steps(target_dir: Path):
    """打印下一步操作"""
    print("\n" + "="*60)
    print("✅ Dev Pipeline Skill 安装完成！")
    print("="*60)
    
    print("\n📖 下一步:\n")
    
    if not (target_dir / "user_requirements.md").exists():
        print("1. 准备需求文档（user_requirements.md 或任何 .md 文件）")
    
    print("2. 初始化工作区:")
    print(f"   cd {target_dir}")
    print("   python -m devpipeline init --prd <需求文档路径>")
    print()
    print("3. 开始执行（参考 SKILL.md）:")
    print("   python -m devpipeline status")
    print("   python -m devpipeline validate --stage stage_01_prd_analysis")
    print("   python -m devpipeline commit --stage stage_01_prd_analysis")
    print()
    print("4. 查看文档:")
    print("   cat SKILL.md           # 完整使用说明")
    print("   cat AGENT_GUIDE.md     # Agent集成指南")
    print("   python -m devpipeline status  # 查看状态")
    print()


def install_as_submodule(source_dir: Path, target_dir: Path, verbose: bool = False):
    """作为git子模块安装"""
    if not target_dir.is_absolute():
        target_dir = target_dir.absolute()
    
    print(f"🔗 安装为Git子模块: {target_dir}")
    
    # 确保在git仓库中
    os.chdir(target_dir)
    result = subprocess.run(["git", "status"], capture_output=True)
    if result.returncode != 0:
        print("❌ 目标目录不是git仓库，无法添加子模块")
        return False
    
    # 添加子模块
    submodule_url = f"file://{source_dir}"
    submodule_path = "dev-pipeline-skill"
    
    result = subprocess.run(["git", "submodule", "add", submodule_url, submodule_path])
    if result.returncode != 0:
        print("❌ 添加子模块失败")
        return False
    
    print(f"✅ 已添加为子模块，路径: {submodule_path}")
    print("💡 后续更新: git submodule update --remote --merge")
    return True


def install_local(source_dir: Path, target_dir: Path, args):
    """本地复制安装"""
    target_path = Path(target_dir).resolve()
    
    # 检查
    can_install, reason = check_target_dir(target_path)
    if not can_install:
        print(f"❌ 无法安装: {reason}")
        print("💡 使用 --force 强制覆盖（注意：会删除冲突文件）")
        return 1
    
    print(f"📦 安装到: {target_path}")
    print(f"   原因: {reason}")
    
    # 复制文件
    copy_skill(source_dir, target_path, args.verbose)
    
    # 创建gitignore
    if not args.no_gitignore:
        create_gitignore(target_path)
    
    # 初始化工作区
    if args.prd:
        init_workspace(target_path, args.prd)
    
    # 打印下一步
    print_next_steps(target_path)
    
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="安装Dev Pipeline Skill到目标项目"
    )
    parser.add_argument(
        "target_dir",
        nargs="?",
        default=".",
        help="目标项目目录（默认为当前目录）"
    )
    parser.add_argument(
        "--prd",
        help="初始化时使用的需求文档路径"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="显示详细输出"
    )
    parser.add_argument(
        "--no-gitignore",
        action="store_true",
        help="不修改.gitignore"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="强制覆盖已有文件"
    )
    parser.add_argument(
        "--as-submodule",
        action="store_true",
        help="安装为git子模块（需在git仓库内）"
    )
    
    args = parser.parse_args()
    
    # 获取当前skill的源目录
    # 假设install.py在 skill根目录
    source_dir = Path(__file__).parent.resolve()
    
    print("="*60)
    print("🚀 Dev Pipeline Skill 安装")
    print("="*60)
    print(f"📂 源目录: {source_dir}")
    print(f"🎯 目标: {args.target_dir}")
    print("="*60 + "\n")
    
    target_dir = Path(args.target_dir).resolve()
    
    # 根据选项执行安装
    if args.as_submodule:
        return install_as_submodule(source_dir, target_dir, args)
    else:
        # 如果force且存在，提示删除
        if args.force and (target_dir / "SKILL.md").exists():
            print("⚠️  --force 选项：将删除已有文件")
            for f in ["executor.py", "config/", "templates/"]:
                path = target_dir / f
                if path.exists():
                    if path.is_dir():
                        shutil.rmtree(path)
                    else:
                        path.unlink()
            print("已清理冲突文件")
        
        return install_local(source_dir, target_dir, args)


if __name__ == "__main__":
    sys.exit(main())
