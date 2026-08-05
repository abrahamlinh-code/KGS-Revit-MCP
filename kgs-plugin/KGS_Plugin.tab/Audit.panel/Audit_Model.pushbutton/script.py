# -*- coding: utf-8 -*-
"""KGS Plugin - Audit Model"""
__title__ = "Audit\nModel"
__author__ = "KGS Architecture"

from pyrevit import forms, revit
from pyrevit.revit import doc
import Autodesk.Revit.DB as DB
import System

def audit_model():
    """Run comprehensive model audit"""
    critical_issues = []
    warnings_list = []
    info_list = []

    # ============================================
    # 1. MODEL WARNINGS
    # ============================================
    warnings = doc.GetWarnings()
    if len(warnings) > 0:
        critical_count = 0
        warning_details = {}

        for warning in warnings:
            desc = warning.GetDescriptionText()
            critical_keywords = ["deleted", "removed", "missing", "not found", "error", "duplicate", "ignored"]

            is_critical = any(keyword in desc.lower() for keyword in critical_keywords)
            if is_critical:
                critical_count += 1

            # Group by warning type
            short_desc = desc[:60]
            if short_desc not in warning_details:
                warning_details[short_desc] = 0
            warning_details[short_desc] += 1

        warnings_list.append("Total Warnings: {}".format(len(warnings)))
        if critical_count > 0:
            critical_issues.append("Critical Warnings: {}".format(critical_count))

        # Show top 5 warning types
        sorted_warnings = sorted(warning_details.items(), key=lambda x: x[1], reverse=True)[:5]
        for wdesc, wcount in sorted_warnings:
            warnings_list.append("  - {}: {}".format(wdesc, wcount))

    # ============================================
    # 2. DUPLICATE ELEMENTS
    # ============================================
    collector = DB.FilteredElementCollector(doc)
    all_elements = collector.WhereElementIsNotElementType().ToElements()

    location_map = {}
    duplicates = 0
    for elem in all_elements:
        try:
            loc = elem.Location
            if loc and hasattr(loc, 'Point'):
                point = loc.Point
                key = "{}_{}_{}".format(round(point.X, 3), round(point.Y, 3), round(point.Z, 3))
                elem_type = elem.GetTypeId().IntegerValue
                full_key = "{}_{}".format(key, elem_type)

                if full_key in location_map:
                    duplicates += 1
                else:
                    location_map[full_key] = elem.Id
        except:
            pass

    if duplicates > 0:
        critical_issues.append("Duplicate Elements: {}".format(duplicates))

    # ============================================
    # 3. ROOMS AUDIT
    # ============================================
    rooms = DB.FilteredElementCollector(doc).OfCategory(DB.BuiltInCategory.OST_Rooms).WhereElementIsNotElementType().ToElements()

    unplaced_rooms = 0
    rooms_no_name = 0
    rooms_no_number = 0
    rooms_overlap = 0

    room_points = []
    for room in rooms:
        try:
            if room.Area == 0:
                unplaced_rooms += 1
            else:
                # Check name
                room_name = room.LookupParameter("Name")
                if room_name and not room_name.AsString():
                    rooms_no_name += 1

                # Check number
                room_number = room.LookupParameter("Number")
                if room_number and not room_number.AsString():
                    rooms_no_number += 1

                # Check overlap (simplified - check if center point is same)
                point = room.Location.Point
                room_key = "{}_{}".format(round(point.X), round(point.Y))
                if room_key in room_points:
                    rooms_overlap += 1
                else:
                    room_points.append(room_key)
        except:
            pass

    if unplaced_rooms > 0:
        warnings_list.append("Unplaced Rooms: {}".format(unplaced_rooms))
    if rooms_no_name > 0:
        warnings_list.append("Rooms without Name: {}".format(rooms_no_name))
    if rooms_no_number > 0:
        warnings_list.append("Rooms without Number: {}".format(rooms_no_number))
    if rooms_overlap > 0:
        critical_issues.append("Overlapping Rooms: {}".format(rooms_overlap))

    # ============================================
    # 4. DOORS & WINDOWS AUDIT
    # ============================================
    # Doors
    doors = DB.FilteredElementCollector(doc).OfCategory(DB.BuiltInCategory.OST_Doors).WhereElementIsNotElementType().ToElements()
    doors_no_room = 0
    doors_no_mark = 0

    for door in doors:
        try:
            # Check if door has room
            room_from = door.ToRoom
            room_to = door.FromRoom
            if not room_from and not room_to:
                doors_no_room += 1

            # Check mark parameter
            mark = door.LookupParameter("Mark")
            if mark and not mark.AsString():
                doors_no_mark += 1
        except:
            pass

    if doors_no_room > 0:
        warnings_list.append("Doors without Room: {}".format(doors_no_room))
    if doors_no_mark > 0:
        info_list.append("Doors without Mark: {}".format(doors_no_mark))

    # Windows
    windows = DB.FilteredElementCollector(doc).OfCategory(DB.BuiltInCategory.OST_Windows).WhereElementIsNotElementType().ToElements()
    windows_no_mark = 0

    for win in windows:
        try:
            mark = win.LookupParameter("Mark")
            if mark and not mark.AsString():
                windows_no_mark += 1
        except:
            pass

    if windows_no_mark > 0:
        info_list.append("Windows without Mark: {}".format(windows_no_mark))

    # ============================================
    # 5. VIEWS AUDIT
    # ============================================
    views = DB.FilteredElementCollector(doc).OfClass(DB.View).ToElements()
    views_no_template = 0
    views_no_name = 0
    view_templates = 0
    unnamed_sheets = 0

    for view in views:
        try:
            if view.IsTemplate:
                view_templates += 1
            else:
                # Check template
                if view.ViewTemplateId.IntegerValue == -1:
                    if view.ViewType in [DB.ViewType.FloorPlan, DB.ViewType.CeilingPlan,
                                         DB.ViewType.Elevation, DB.ViewType.Section,
                                         DB.ViewType.ThreeD]:
                        views_no_template += 1

                # Check name
                if not view.Name or view.Name.StartsWith("{"):
                    views_no_name += 1
        except:
            pass

    if views_no_template > 0:
        warnings_list.append("Views without Template: {}".format(views_no_template))
    if views_no_name > 0:
        info_list.append("Views with invalid names: {}".format(views_no_name))

    info_list.append("View Templates: {}".format(view_templates))

    # ============================================
    # 6. SHEETS AUDIT
    # ============================================
    sheets = DB.FilteredElementCollector(doc).OfCategory(DB.BuiltInCategory.OST_Sheets).WhereElementIsNotElementType().ToElements()

    sheets_no_number = 0
    sheets_no_name = 0
    sheets_empty = 0

    for sheet in sheets:
        try:
            # Check sheet number
            sheet_number = sheet.SheetNumber
            if not sheet_number:
                sheets_no_number += 1

            # Check sheet name
            sheet_name = sheet.Name
            if not sheet_name:
                sheets_no_name += 1

            # Check if sheet has views
            viewports = DB.FilteredElementCollector(doc).OfCategory(DB.BuiltInCategory.OST_Viewports)
            sheet_viewports = [vp for vp in viewports.ToElements() if vp.SheetId == sheet.Id]
            if len(sheet_viewports) == 0:
                sheets_empty += 1
        except:
            pass

    if sheets_no_number > 0:
        critical_issues.append("Sheets without Number: {}".format(sheets_no_number))
    if sheets_no_name > 0:
        warnings_list.append("Sheets without Name: {}".format(sheets_no_name))
    if sheets_empty > 0:
        info_list.append("Empty Sheets: {}".format(sheets_empty))

    # ============================================
    # 7. LEVELS & GRIDS AUDIT
    # ============================================
    levels = DB.FilteredElementCollector(doc).OfClass(DB.Level).WhereElementIsNotElementType().ToElements()
    grids = DB.FilteredElementCollector(doc).OfClass(DB.Grid).WhereElementIsNotElementType().ToElements()

    levels_no_name = 0
    grids_no_name = 0

    for level in levels:
        try:
            if not level.Name:
                levels_no_name += 1
        except:
            pass

    for grid in grids:
        try:
            if not grid.Name:
                grids_no_name += 1
        except:
            pass

    if levels_no_name > 0:
        warnings_list.append("Levels without Name: {}".format(levels_no_name))
    if grids_no_name > 0:
        warnings_list.append("Grids without Name: {}".format(grids_no_name))

    info_list.append("Total Levels: {}".format(len(levels)))
    info_list.append("Total Grids: {}".format(len(grids)))

    # ============================================
    # 8. ELEMENTS FAR FROM ORIGIN
    # ============================================
    elements_far = 0
    for elem in all_elements[:2000]:  # Sample first 2000
        try:
            loc = elem.Location
            if loc and hasattr(loc, 'Point'):
                point = loc.Point
                distance = (point.X**2 + point.Y**2 + point.Z**2)**0.5
                if distance > 50000:  # 50km
                    elements_far += 1
        except:
            pass

    if elements_far > 0:
        critical_issues.append("Elements far from origin: {}".format(elements_far))

    # ============================================
    # 9. WORKSETS AUDIT
    # ============================================
    try:
        workset_table = doc.GetWorksetTable()
        worksets = DB.FilteredElementCollector(doc).OfClass(DB.Workset)
        workset_count = 0
        for ws in worksets.ToElements():
            workset_count += 1

        if workset_count > 0:
            info_list.append("Worksets: {}".format(workset_count))
    except:
        pass

    # ============================================
    # 10. FAMILIES AUDIT
    # ============================================
    families = DB.FilteredElementCollector(doc).OfClass(DB.Family)
    family_count = 0
    for f in families.ToElements():
        family_count += 1

    info_list.append("Loaded Families: {}".format(family_count))

    # ============================================
    # BUILD REPORT
    # ============================================
    report_lines = []
    report_lines.append("=" * 60)
    report_lines.append("KGS MODEL AUDIT REPORT")
    report_lines.append("=" * 60)
    report_lines.append("")

    # Critical Issues
    if critical_issues:
        report_lines.append("CRITICAL ISSUES [MUST FIX]:")
        report_lines.append("-" * 60)
        for issue in critical_issues:
            report_lines.append("  [!!!] {}".format(issue))
        report_lines.append("")

    # Warnings
    if warnings_list:
        report_lines.append("WARNINGS [SHOULD FIX]:")
        report_lines.append("-" * 60)
        for warning in warnings_list:
            report_lines.append("  [!] {}".format(warning))
        report_lines.append("")

    # Info
    if info_list:
        report_lines.append("MODEL INFO:")
        report_lines.append("-" * 60)
        for info in info_list:
            report_lines.append("  - {}".format(info))
        report_lines.append("")

    # Summary
    report_lines.append("=" * 60)
    report_lines.append("SUMMARY:")
    report_lines.append("  Critical Issues: {}".format(len(critical_issues)))
    report_lines.append("  Warnings: {}".format(len(warnings_list)))
    report_lines.append("  Info Items: {}".format(len(info_list)))
    report_lines.append("=" * 60)

    # Show report
    forms.alert("\n".join(report_lines), title="KGS Audit Model")


if __name__ == "__main__":
    audit_model()
