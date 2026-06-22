"""
Generates 5 mock industrial documents as PDFs to populate the sample knowledge base.
These are self-authored sample documents (free, no licensing issues) that mimic the
TYPES of documents described in the problem statement: safety procedures, maintenance
logs, inspection reports, equipment manuals, and incident reports.

Run once: python generate_sample_docs.py
"""

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
import os

OUT_DIR = "data"
os.makedirs(OUT_DIR, exist_ok=True)

styles = getSampleStyleSheet()
title_style = ParagraphStyle("DocTitle", parent=styles["Title"], fontSize=16)
h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=12, spaceBefore=10)
body = styles["Normal"]


def make_pdf(filename, title, sections):
    doc = SimpleDocTemplate(os.path.join(OUT_DIR, filename), pagesize=letter,
                             topMargin=0.75 * inch, bottomMargin=0.75 * inch)
    story = [Paragraph(title, title_style), Spacer(1, 14)]
    for heading, paragraphs in sections:
        story.append(Paragraph(heading, h2))
        for p in paragraphs:
            story.append(Paragraph(p, body))
            story.append(Spacer(1, 6))
    doc.build(story)
    print(f"Created {filename}")


# 1. Safety Procedure (SOP)
make_pdf(
    "SOP-204_Confined_Space_Entry.pdf",
    "Standard Operating Procedure SOP-204: Confined Space Entry",
    [
        ("1. Purpose", [
            "This procedure defines the mandatory steps for safe entry into confined spaces "
            "including coke oven battery galleries, storage tanks, and pipe trenches across "
            "the plant. It applies to all permit-to-work holders and supervising safety officers."]),
        ("2. Pre-Entry Requirements", [
            "A valid Confined Space Entry Permit must be issued by the Area Safety Officer before "
            "any entry. Gas testing for Oxygen, H2S, CO and LEL must be performed and logged no more "
            "than 30 minutes prior to entry. Entry is prohibited if Oxygen reads below 19.5% or above "
            "23.5%, or if any toxic gas reading exceeds the permissible exposure limit defined in "
            "Factory Act Schedule 8.",
            "If hot work or maintenance activity is scheduled within 15 meters of the confined space "
            "within the same shift, the Permit Issuing Authority must cross-check both permits for "
            "conflicting hazards before approval."]),
        ("3. Continuous Monitoring", [
            "A standby attendant equipped with a calibrated multi-gas detector must remain at the "
            "entry point for the full duration of entry. Gas readings must be logged at 15-minute "
            "intervals on Form SF-12. Any sudden rise in gas pressure or unexpected sensor alarm "
            "must trigger immediate evacuation and a stop-work order, regardless of remaining task "
            "completion."]),
        ("4. Emergency Response", [
            "In the event of a gas alarm, all personnel must evacuate via the nearest marked exit. "
            "The Area Safety Officer must immediately notify the Central Control Room and Emergency "
            "Response Team. Re-entry is prohibited until the area is re-tested and cleared by a "
            "certified Safety Officer."]),
    ],
)

# 2. Maintenance Log
make_pdf(
    "Maintenance_Log_CokeOven_Battery3_Q1FY26.pdf",
    "Maintenance Log: Coke Oven Battery 3 - Q1 FY26",
    [
        ("Equipment Reference", [
            "Equipment Tag: COB-3-GAS-VLV-014 (Gas Pressure Relief Valve, Battery 3, Gallery B). "
            "Last major overhaul: November 2024. Inspection frequency: Monthly."]),
        ("Entry: 14 Jan 2026", [
            "Routine inspection found gas pressure relief valve COB-3-GAS-VLV-014 showing slow "
            "response time during test cycle (4.8 seconds vs. specified 2.0 seconds maximum). "
            "Maintenance team flagged for replacement but valve was returned to service pending "
            "parts availability. Work Order WO-22841 raised."]),
        ("Entry: 02 Feb 2026", [
            "Replacement part for COB-3-GAS-VLV-014 still pending from vendor (lead time 6 weeks). "
            "Interim mitigation: increased manual gas pressure check frequency from daily to twice "
            "daily per Shift Supervisor instruction. No automated alert linkage was configured "
            "between the gas sensor system and the maintenance scheduling system at this time."]),
        ("Entry: 20 Feb 2026", [
            "Manual log shows gas pressure readings trending upward over the past 5 days in Gallery "
            "B (from baseline 1.2 kPa to 2.1 kPa). No automated threshold alert was triggered as the "
            "SCADA alarm threshold is set at 3.5 kPa. Maintenance team notes were not cross-referenced "
            "with the live SCADA trend by the control room during this period."]),
    ],
)

# 3. Inspection Report
make_pdf(
    "Inspection_Report_Gas_Detection_System_Jan2026.pdf",
    "Statutory Inspection Report: Gas Detection System - January 2026",
    [
        ("Scope", [
            "Annual statutory inspection of fixed gas detection sensors across Coke Oven Battery "
            "1, 2 and 3 as required under OISD-STD-117 and the Factory Act."]),
        ("Findings", [
            "All 42 fixed gas sensors tested were within calibration tolerance. However, the audit "
            "noted that gas sensor alarms are routed only to the local SCADA HMI screen in the "
            "control room and are not cross-linked to the active permit-to-work system or to "
            "maintenance work order data. This means a gas sensor reading trending toward an alarm "
            "threshold during an active maintenance permit in the same zone would not generate any "
            "combined or escalated alert.",
            "Recommendation: Implement an integration layer that correlates real-time gas readings "
            "with active permits and maintenance status to flag compound risk conditions before "
            "threshold breach, not only after."]),
        ("Compliance Status", [
            "Sensor calibration: Compliant. Alarm routing and cross-system integration: "
            "Non-conformance raised (NCR-2026-0019), corrective action due within 60 days."]),
    ],
)

# 4. Equipment Manual Excerpt
make_pdf(
    "OEM_Manual_Excerpt_Gas_Pressure_Sensor_Model_GP400.pdf",
    "OEM Manual Excerpt: Gas Pressure Sensor Model GP-400",
    [
        ("Technical Specifications", [
            "Operating range: 0-10 kPa. Accuracy: +/- 0.5% of full scale. Response time: 2.0 seconds "
            "maximum at rated accuracy. Recommended recalibration interval: every 6 months or after "
            "any reading exceeding 80% of rated range for more than 10 minutes."]),
        ("Maintenance Guidance", [
            "If response time during routine test exceeds 3.0 seconds, the sensor diaphragm should "
            "be inspected for particulate fouling. Continued operation beyond 4.0 seconds response "
            "time is not recommended by the manufacturer as it indicates degraded sensing reliability "
            "and may cause delayed alarm activation during a genuine pressure excursion."]),
        ("Warning", [
            "Operating this sensor beyond its recommended response-time threshold in a hazardous gas "
            "environment may result in delayed detection of dangerous pressure build-up. The "
            "manufacturer recommends immediate replacement rather than continued monitoring once "
            "response time exceeds 4.0 seconds."]),
    ],
)

# 5. Incident / Near-Miss Report
make_pdf(
    "NearMiss_Report_2025_0341.pdf",
    "Near-Miss Report NM-2025-0341",
    [
        ("Location & Date", [
            "Coke Oven Battery 2, Gallery A. 18 November 2025, Night Shift."]),
        ("Description", [
            "Gas pressure relief valve in Gallery A showed delayed response during a routine test "
            "(3.6 seconds). Maintenance team noted the delay in the shift log but no work order was "
            "raised immediately as the valve still passed the maximum acceptable threshold of 4.0 "
            "seconds at the time. Three weeks later, a similar valve in the same battery line failed "
            "during an actual pressure excursion, requiring emergency venting."]),
        ("Root Cause", [
            "Investigation found that degrading response time trends across multiple readings over "
            "time were not tracked or flagged, even though individual readings passed threshold "
            "checks. Each reading was evaluated in isolation rather than as part of a degradation "
            "trend."]),
        ("Corrective Action", [
            "Recommend implementing trend-based monitoring rather than single-point threshold checks "
            "for safety-critical gas detection and relief equipment, with automatic flagging when "
            "response time degrades by more than 25% from baseline across three consecutive tests."]),
    ],
)

print("\nAll 5 sample documents generated in ./data/")
