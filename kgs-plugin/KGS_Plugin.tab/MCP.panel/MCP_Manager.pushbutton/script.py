# -*- coding: utf-8 -*-
"""KGS Plugin - MCP Server Manager"""
__title__ = "MCP\nManager"
__author__ = "KGS Architecture"

from pyrevit import forms
import os
import json

CONFIG_FILE = os.path.join(os.getenv('APPDATA'), 'Claude', 'claude_desktop_config.json')

DEFAULT_MCP_SERVERS = {
    "rvt-mcp": {
        "name": "rvt-mcp (bimwright)",
        "command": "uvx",
        "args": ["rvt-mcp"],
        "tools": "220+"
    },
    "revit-mcp": {
        "name": "revit-mcp (shuotao)",
        "command": "npx",
        "args": ["-y", "@shuotao/revit-mcp"],
        "tools": "167"
    },
    "mcp-server-for-revit": {
        "name": "mcp-server-for-revit",
        "command": "npx",
        "args": ["-y", "@cm01qR0m/mcp-server-for-revit"],
        "tools": "40"
    },
    "revit-claude-mcp": {
        "name": "revit-claude-mcp",
        "command": "npx",
        "args": ["-y", "@uv-tech/revit-claude-mcp"],
        "tools": "40"
    }
}


def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        except:
            pass
    return {"mcpServers": {}}


def save_config(config):
    config_dir = os.path.dirname(CONFIG_FILE)
    if config_dir and not os.path.exists(config_dir):
        try:
            os.makedirs(config_dir)
        except:
            pass
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=2)


def show_manager():
    config = load_config()
    mcp_servers = config.get("mcpServers", {})

    # Build menu items
    items = []
    for key, server in DEFAULT_MCP_SERVERS.items():
        enabled = key in mcp_servers
        status = "[ON]" if enabled else "[OFF]"
        items.append("{} {} ({} tools)".format(status, server["name"], server["tools"]))

    # Show selection
    selected = forms.CommandSwitchWindow.show(
        items,
        message="Click to toggle MCP Server ON/OFF",
        title="KGS MCP Manager"
    )

    if selected:
        # Find which was selected
        for i, item in enumerate(items):
            if item == selected:
                key = DEFAULT_MCP_SERVERS.keys()[i]
                server = DEFAULT_MCP_SERVERS[key]
                currently_enabled = key in mcp_servers

                # Toggle
                if currently_enabled:
                    del config["mcpServers"][key]
                    action = "disabled"
                else:
                    config["mcpServers"][key] = {
                        "command": server["command"],
                        "args": server["args"]
                    }
                    action = "enabled"

                save_config(config)
                forms.alert(
                    "{} has been {}.\n\nRestart Claude Desktop to apply.".format(server["name"], action),
                    title="KGS MCP Manager"
                )
                break


if __name__ == "__main__":
    show_manager()
