"""Telco KYC & Business Support — shared constants."""

APP_NAME = "Telco KYC & Business Support Portal"
APP_VERSION = "1.0.0"
DISCLAIMER = ("Demo portfolio project. Not affiliated with, endorsed by, or connected to "
              "Mascom Wireless (Pty) Ltd. All customer data is synthetic.")
ORG_NAME = "Telco Business Support Division"
DIVISION = "Business Support"
LOCATION = "Gaborone, Botswana"
CONTACT_CENTER = {"Prepaid": "124", "Postpaid": "129"}

CURRENCY_CODE = "BWP"
CURRENCY_SYMBOL = "P"

SLA_MATRIX = {
    "P1-Critical": {"response_hours": 1,  "resolution_hours": 4},
    "P2-High":     {"response_hours": 4,  "resolution_hours": 24},
    "P3-Medium":   {"response_hours": 8,  "resolution_hours": 72},
    "P4-Low":      {"response_hours": 24, "resolution_hours": 120},
}

PRIORITIES = list(SLA_MATRIX.keys())

ROLES = ["Intern", "Business Support Officer", "Team Lead", "Manager"]

KYC_PLATFORMS = [
    "Digital KYC Portal",
    "MySpache KYC",
    "Agent KYC App",
    "Retail KYC Terminal",
]

KYC_QUERY_CATEGORIES = [
    "ID Verification Failure",
    "Document Mismatch",
    "Biometric Capture Error",
    "Address Proof Rejected",
    "SIM Registration Block",
    "Duplicate KYC Profile",
    "Data Sync Failure",
    "Other",
]

KYC_STATUSES = [
    "Open", "In Progress", "Pending Customer", "Escalated", "Resolved", "Closed",
]

KYC_ID_TYPES = ["Omang", "Passport", "Driver Licence"]

PLATFORM_STATUSES = ["Operational", "Degraded", "Down", "Maintenance"]

QA_TEST_TYPES = [
    "Functional", "Regression", "UAT", "Smoke", "Performance", "Security",
]
QA_RESULTS = ["Pass", "Fail", "Blocked", "Skipped"]
QA_SEVERITIES = ["Critical", "High", "Medium", "Low"]

RECON_SOURCES = ["CRM", "Billing", "Digital KYC", "MySpache"]
RECON_TARGETS = ["Data Warehouse", "Core Network", "Finance Ledger"]
RECON_STATUSES = ["Balanced", "Warning", "Discrepancy"]

ESCALATION_TIERS = {
    1: {"from_role": "Intern",                   "to_role": "Business Support Officer"},
    2: {"from_role": "Business Support Officer", "to_role": "Team Lead"},
    3: {"from_role": "Team Lead",                "to_role": "Manager"},
    4: {"from_role": "Manager",                  "to_role": "Executive"},
}

FEEDBACK_CHANNELS = [
    "Call Center", "Email", "Walk-in", "MySpache App", "Social Media", "Retail Store",
]

FEEDBACK_CATEGORIES = [
    "Network Quality", "Billing Dispute", "KYC Registration", "SIM Swap",
    "Data Bundle", "Voice Service", "Customer Service", "MySpache", "Other",
]

DEV_BOARD_COLUMNS = ["To Do", "In Progress", "In Review", "Done"]
DEV_ENVIRONMENTS = ["Dev", "Staging", "Production"]
DEV_PRIORITIES = ["Critical", "High", "Medium", "Low"]

MASCOM_BLUE = "#0A2E5C"
MASCOM_BLUE_LIGHT = "#1E4A8A"
MASCOM_ORANGE = "#F58220"
MASCOM_GREY_BG = "#F0F4F8"
MASCOM_TEXT = "#1A1A1A"
MASCOM_MUTED = "#6B7896"
MASCOM_BORDER = "#E3E8F0"
