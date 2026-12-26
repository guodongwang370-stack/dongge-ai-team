#!/usr/bin/env python3
"""Copy entire employee folder to an explicit new destination. No shell or network."""
import argparse, shutil
from pathlib import Path
from employee import BASE, init, require
p=argparse.ArgumentParser();p.add_argument('--skill-dir',required=True,help='Full new folder path, e.g. ~/.agents/skills/dongge-moments-agent');p.add_argument('--workspace',required=True);p.add_argument('--config');a=p.parse_args()
dest=Path(a.skill_dir).expanduser().resolve();workspace=Path(a.workspace).expanduser().resolve()
require(not dest.exists(),'目标skill已存在：不覆盖。请先核对版本，再选择新的目录')
require(dest not in BASE.parents and BASE not in dest.parents and dest!=BASE,'不能把安装包复制进自身或其父目录')
require(not workspace.exists() or not any(workspace.iterdir()),'工作区已存在且非空：停止，避免覆盖')
require(dest!=workspace and dest not in workspace.parents and workspace not in dest.parents,'skill目录和数据工作区须彼此独立')
shutil.copytree(BASE,dest,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
try:init(workspace,a.config)
except Exception:
    print('skill文件已复制，但工作区初始化失败；保留文件供排查，未删除用户目录。');raise
print('安装完成：'+str(dest));print('工作区：'+str(workspace));print('请阅读安全审查.md；未创建定时任务、未授权账号、未发送消息。')
