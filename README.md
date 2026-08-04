# KGS-Revit-MCP

**Bộ MCP Server kết nối AI với Autodesk Revit** - dành cho KGS Architecture.

## 📦 Tổng quan

Bộ công cụ này cho phép AI (Claude, Cline, Codex...) điều khiển Autodesk Revit thông qua Model Context Protocol (MCP). Gồm 3 MCP server bổ sung cho nhau:

| MCP Server | Nguồn | Tools | Điểm mạnh |
|-----------|-------|-------|-----------|
| `mcp-server-for-revit` | [mcp-servers-for-revit](https://github.com/mcp-servers-for-revit/mcp-servers-for-revit) | 23 | Cơ bản, ổn định |
| `rvt-mcp` | [bimwright/rvt-mcp](https://github.com/bimwright/rvt-mcp) | 220 | Audit, materials, families, export |
| `revit-mcp-shuotao` | [shuotao/REVIT_MCP_study](https://github.com/shuotao/REVIT_MCP_study) | 167 | Clash detection, compliance |

## 🚀 Cài đặt

### 1. mcp-server-for-revit (bản chính hãng)

**Plugin Revit:** Tải release ZIP từ [Releases](https://github.com/mcp-servers-for-revit/mcp-servers-for-revit/releases) → giải nén vào `%AppData%\Autodesk\Revit\Addins\<version>\`

**MCP Server:**
```bash
npm install -g mcp-server-for-revit
```

### 2. rvt-mcp (bimwright) - MẠNH NHẤT

```powershell
$tag = (Invoke-RestMethod https://api.github.com/repos/bimwright/rvt-mcp/releases/latest).tag_name
$zip = "$env:TEMP\RvtMcp.Setup-$tag-win-x64.zip"
$dir = "$env:TEMP\RvtMcp.Setup-$tag-win-x64"
Invoke-WebRequest "https://github.com/bimwright/rvt-mcp/releases/download/$tag/RvtMcp.Setup-$tag-win-x64.zip" -OutFile $zip
Expand-Archive $zip -DestinationPath $dir -Force
powershell -ExecutionPolicy Bypass -File "$dir\install.ps1"
```

Hỗ trợ Revit 2022-2027. Server cài tại `%LOCALAPPDATA%\RvtMcp\rvt\server\<version>\rvt-mcp.exe`.

### 3. revit-mcp-shuotao (clash detection)

```powershell
git clone https://github.com/shuotao/REVIT_MCP_study.git
cd REVIT_MCP_study
powershell -ExecutionPolicy Bypass -File scripts/setup.ps1 -NonInteractive -RevitVersions "2026"
```

Yêu cầu: .NET 8 SDK, .NET 10 SDK, Nice3point.Revit.Templates.

## ⚙️ Cấu hình MCP (VS Code `mcp.json`)

```json
{
  "servers": {
    "mcp-server-for-revit": {
      "type": "stdio",
      "command": "node",
      "args": ["C:/Users/abrah/AppData/Roaming/npm/node_modules/mcp-server-for-revit/build/index.js"]
    },
    "rvt-mcp": {
      "type": "stdio",
      "command": "C:/Users/abrah/AppData/Local/RvtMcp/rvt/server/0.5.0/rvt-mcp.exe"
    },
    "revit-mcp-shuotao": {
      "type": "stdio",
      "command": "node",
      "args": ["C:/Users/abrah/REVIT_MCP_study/MCP-Server/build/index.js"]
    }
  }
}
```

## 📋 Lưu ý quan trọng

- **Chỉ 1 MCP kết nối Revit tại 1 thời điểm** (shuotao giữ lock port 8964, bimwright dùng Named Pipe riêng)
- Cần **mở Revit** và bật MCP service từ ribbon trước khi dùng
- Cần **khởi động lại VS Code** sau khi thêm MCP server mới

## 📊 Báo cáo Audit

Xem báo cáo audit chi tiết dự án **Swan Lake Villa** trong thư mục [`audit/`](audit/):
- `audit-report.pdf` - Báo cáo PDF
- `audit-report.html` - Báo cáo HTML (chỉnh sửa được)

## 📁 Cấu trúc

```
KGS-Revit-MCP/
├── audit/               # Báo cáo audit
│   ├── audit-report.pdf
│   └── audit-report.html
├── docs/                # Tài liệu
└── README.md
```

## 📄 License

Apache 2.0