#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
AI Ops Platform - Django管理工具
AI Ops Platform - Django Management Utility

功能描述 / Function Description:
- Django命令行管理工具 / Django Command-line Management Tool
- 数据库迁移执行 / Database Migration Execution
- 开发服务器启动 / Development Server Startup
- 用户管理命令 / User Management Commands
- 静态文件收集 / Static Files Collection

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

import os
import sys


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ops_platform.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
