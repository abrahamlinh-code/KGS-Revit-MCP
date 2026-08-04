# -*- coding: utf-8 -*-
"""KGS Plugin - Audit Model"""
__title__ = "Audit\nModel"
__author__ = "KGS Architecture"
__doc__ = "Kiem tra canh bao model Revit"

from pyrevit import revit, forms, script
from Autodesk.Revit.DB import Document

doc = revit.doc
warnings = doc.GetWarnings()

warning_groups = {}
for w in warnings:
    desc = w.GetDescriptionText()
    if desc not in warning_groups:
        warning_groups[desc] = []
    warning_groups[desc].append(w)

lines = []
lines.append("KGS Model Audit Report")
lines.append("Project: " + doc.Title)
lines.append("Total Warnings: " + str(len(warnings)))
lines.append("Unique Types: " + str(len(warning_groups)))
lines.append("")

sorted_warnings = sorted(warning_groups.items(), key=lambda x: len(x[1]), reverse=True)

for desc, items in sorted_warnings[:10]:
    count = len(items)
    lines.append("[" + str(count) + "] " + desc[:80])

if len(sorted_warnings) > 10:
    lines.append("")
    lines.append("... and " + str(len(sorted_warnings) - 10) + " more warning types")

lines.append("")
lines.append("Tip: Use rvt-mcp (bimwright) for detailed audit")

msg = "\n".join(lines)
forms.alert(msg, title="KGS Audit Model", warn=False)
