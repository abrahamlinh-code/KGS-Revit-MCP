# -*- coding: utf-8 -*-
"""KGS Plugin - Welcome Button"""
__title__ = "Welcome to\nKGS"
__author__ = "KGS Architecture"
__doc__ = "Hiển thị thông điệp chào mừng KGS Architecture"

from pyrevit import revit, forms, script

# Hiển thị dialog chào mừng
msg = (
    "Welcome to KGS Architecture!\n\n"
    "KGS Plugin - Revit MCP & Audit Tools\n"
    "Version 1.0.0\n\n"
    "MCP Servers:\n"
    "  - mcp-server-for-revit (23 tools)\n"
    "  - rvt-mcp / bimwright (220 tools)\n"
    "  - revit-mcp / shuotao (167 tools)\n"
    "  - revit-claude-mcp / UV-Tech (40 tools)\n\n"
    "Total: 450+ MCP tools for Revit\n\n"
    "GitHub: github.com/abrahamlinh-code/KGS-Revit-MCP"
)

forms.alert(msg, title="Welcome to KGS", warn=False)