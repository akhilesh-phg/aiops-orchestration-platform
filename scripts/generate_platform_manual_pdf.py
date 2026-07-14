#!/usr/bin/env python3
"""
AIOps Orchestration Platform — PDF Manual Generator

Generates a professional, car-manual-style PDF with:
  - Clickable table of contents with page numbers
  - Numbered sections with clear visual demarcation
  - Header/footer on every page
  - Info boxes, warning boxes, checklists
  - Professional typography and color scheme
"""

from __future__ import annotations

import os
from fpdf import FPDF

# ── Brand palette ──────────────────────────────────────────────
BRAND_PURPLE = (88, 28, 135)       # Primary header
BRAND_PURPLE_LIGHT = (147, 51, 234) # Sub-headers
BRAND_DARK = (30, 30, 36)          # Body text
BRAND_GRAY = (107, 114, 128)       # Captions / secondary
BRAND_BLUE = (37, 99, 235)         # Links / accent
BRAND_GREEN = (22, 163, 74)        # Success / checkmarks
BRAND_AMBER = (217, 119, 6)        # Warning
BRAND_RED = (220, 38, 38)          # Danger
BG_LIGHT = (248, 248, 255)         # Light box background
BG_BLUE = (239, 246, 255)          # Info box
BG_AMBER = (255, 251, 235)         # Warning box
BG_GREEN = (240, 253, 244)         # Tip box
BORDER_PURPLE = (168, 85, 247)
TABLE_HEADER_BG = (88, 28, 135)
TABLE_ALT_ROW = (245, 243, 255)
WHITE = (255, 255, 255)


class PlatformManualPDF(FPDF):
    """Custom PDF class with branded headers/footers and utility methods."""

    def __init__(self):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.set_auto_page_break(auto=True, margin=25)
        self.set_left_margin(20)
        self.set_right_margin(20)
        self.toc_entries: list[tuple[int, str, int, str]] = []
        self.current_chapter = ""
        self.is_cover = False
        self.is_toc = False

    # ── Header / Footer ───────────────────────────────────────
    def header(self):
        if self.is_cover or self.is_toc:
            return
        self.set_y(8)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(*BRAND_GRAY)
        self.cell(0, 5, "AIOps Orchestration Platform  |  Platform Manual v1.0", align="L")
        self.cell(0, 5, self.current_chapter, align="R", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(*BORDER_PURPLE)
        self.set_line_width(0.4)
        self.line(20, 15, self.w - 20, 15)
        self.set_y(20)

    def footer(self):
        if self.is_cover:
            return
        self.set_y(-15)
        self.set_draw_color(*BORDER_PURPLE)
        self.set_line_width(0.3)
        self.line(20, self.h - 18, self.w - 20, self.h - 18)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(*BRAND_GRAY)
        self.cell(0, 10, "Confidential  |  Purplehornbill", align="L")
        self.cell(0, 10, f"Page {self.page_no()}", align="R")

    # ── TOC bookmark helper ───────────────────────────────────
    def add_toc_entry(self, level: int, title: str, link_name: str):
        self.toc_entries.append((level, title, self.page_no(), link_name))

    # ── Section helpers ───────────────────────────────────────
    def chapter_title(self, number: str, title: str):
        link_name = f"ch_{number}"
        self.add_page()
        self.current_chapter = f"Chapter {number}"
        self.start_section(f"{number}. {title}", level=0)
        self.add_toc_entry(0, f"{number}. {title}", link_name)

        # Purple band
        self.set_fill_color(*BRAND_PURPLE)
        self.rect(0, 20, self.w, 28, "F")
        self.set_y(22)
        self.set_font("Helvetica", "B", 28)
        self.set_text_color(*WHITE)
        self.cell(0, 12, f"  {number}", align="L", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "B", 16)
        self.cell(0, 10, f"  {title}", align="L", new_x="LMARGIN", new_y="NEXT")
        self.set_y(55)
        self.set_text_color(*BRAND_DARK)

    def section_title(self, number: str, title: str):
        link_name = f"sec_{number}"
        self.add_toc_entry(1, f"{number}  {title}", link_name)
        self.start_section(f"{number} {title}", level=1)
        self.ln(4)
        if self.get_y() > self.h - 40:
            self.add_page()
        self.set_draw_color(*BRAND_PURPLE_LIGHT)
        self.set_line_width(0.6)
        self.line(20, self.get_y(), self.w - 20, self.get_y())
        self.ln(3)
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(*BRAND_PURPLE_LIGHT)
        self.cell(0, 8, f"{number}  {title}", new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(*BRAND_DARK)
        self.ln(2)

    def subsection_title(self, title: str):
        if self.get_y() > self.h - 30:
            self.add_page()
        self.ln(2)
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(*BRAND_PURPLE)
        self.cell(0, 7, title, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(*BRAND_DARK)
        self.ln(1)

    # ── Text helpers ──────────────────────────────────────────
    def body(self, text: str):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(*BRAND_DARK)
        self.multi_cell(0, 5.5, text)
        self.ln(2)

    def bold_body(self, text: str):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(*BRAND_DARK)
        self.multi_cell(0, 5.5, text)
        self.ln(2)

    def bullet(self, text: str, indent: int = 6):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(*BRAND_DARK)
        x = self.get_x()
        self.set_x(x + indent)
        self.cell(4, 5.5, "-")
        self.multi_cell(0, 5.5, text)
        self.set_x(x)

    def numbered_item(self, num: int, text: str, indent: int = 6):
        self.set_font("Helvetica", "", 10)
        x = self.get_x()
        self.set_x(x + indent)
        self.set_font("Helvetica", "B", 10)
        self.cell(8, 5.5, f"{num}.")
        self.set_font("Helvetica", "", 10)
        self.multi_cell(0, 5.5, text)
        self.set_x(x)

    def checklist(self, text: str):
        self.set_font("Helvetica", "", 10)
        x = self.get_x()
        self.set_x(x + 6)
        self.set_draw_color(*BRAND_GRAY)
        y = self.get_y()
        self.rect(x + 6, y + 1, 3.5, 3.5)
        self.set_x(x + 13)
        self.multi_cell(0, 5.5, text)
        self.set_x(x)

    # ── Box helpers ───────────────────────────────────────────
    def info_box(self, title: str, text: str):
        self._colored_box(BG_BLUE, BRAND_BLUE, title, text)

    def warning_box(self, title: str, text: str):
        self._colored_box(BG_AMBER, BRAND_AMBER, title, text)

    def tip_box(self, title: str, text: str):
        self._colored_box(BG_GREEN, BRAND_GREEN, title, text)

    def _colored_box(self, bg, accent, title: str, text: str):
        if self.get_y() > self.h - 45:
            self.add_page()
        w = self.w - 40
        x0 = 20
        y0 = self.get_y()
        self.set_fill_color(*bg)
        self.rect(x0, y0, w, 1, "F")  # placeholder height — overwritten
        self.set_draw_color(*accent)
        self.set_line_width(0.8)
        self.line(x0, y0, x0, y0 + 1)  # left accent bar placeholder
        self.set_x(x0 + 4)
        self.set_y(y0 + 2)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(*accent)
        self.cell(0, 5, title, new_x="LMARGIN", new_y="NEXT")
        self.set_x(x0 + 4)
        self.set_font("Helvetica", "", 9.5)
        self.set_text_color(*BRAND_DARK)
        self.multi_cell(w - 8, 5, text)
        y1 = self.get_y() + 2
        box_h = y1 - y0
        self.set_fill_color(*bg)
        self.rect(x0, y0, w, box_h, "F")
        self.line(x0, y0, x0, y1)

        # Re-render text on top of box
        self.set_y(y0 + 2)
        self.set_x(x0 + 4)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(*accent)
        self.cell(0, 5, title, new_x="LMARGIN", new_y="NEXT")
        self.set_x(x0 + 4)
        self.set_font("Helvetica", "", 9.5)
        self.set_text_color(*BRAND_DARK)
        self.multi_cell(w - 8, 5, text)
        self.ln(4)

    # ── Table helper ──────────────────────────────────────────
    def styled_table(self, headers: list[str], rows: list[list[str]],
                     col_widths: list[float] | None = None):
        if self.get_y() > self.h - 30:
            self.add_page()
        w_avail = self.w - 40
        n = len(headers)
        if col_widths is None:
            col_widths = [w_avail / n] * n
        else:
            total = sum(col_widths)
            col_widths = [c / total * w_avail for c in col_widths]

        line_h = 6
        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(*TABLE_HEADER_BG)
        self.set_text_color(*WHITE)
        for i, h in enumerate(headers):
            self.cell(col_widths[i], line_h + 2, f" {h}", border=1, fill=True)
        self.ln()

        self.set_font("Helvetica", "", 9)
        self.set_text_color(*BRAND_DARK)
        for row_idx, row in enumerate(rows):
            if self.get_y() > self.h - 20:
                self.add_page()
                # Re-render header
                self.set_font("Helvetica", "B", 9)
                self.set_fill_color(*TABLE_HEADER_BG)
                self.set_text_color(*WHITE)
                for i, h in enumerate(headers):
                    self.cell(col_widths[i], line_h + 2, f" {h}", border=1, fill=True)
                self.ln()
                self.set_font("Helvetica", "", 9)
                self.set_text_color(*BRAND_DARK)

            if row_idx % 2 == 1:
                self.set_fill_color(*TABLE_ALT_ROW)
                fill = True
            else:
                self.set_fill_color(*WHITE)
                fill = True

            max_lines = 1
            cell_texts = []
            for i, cell in enumerate(row):
                cw = col_widths[i] - 2
                n_lines = max(1, len(self.multi_cell(cw, line_h, f" {cell}", dry_run=True, output="LINES")))
                max_lines = max(max_lines, n_lines)
                cell_texts.append(cell)

            row_h = max_lines * line_h
            y_before = self.get_y()
            x_start = self.get_x()
            for i, cell in enumerate(cell_texts):
                x = x_start + sum(col_widths[:i])
                self.set_xy(x, y_before)
                if row_idx % 2 == 1:
                    self.set_fill_color(*TABLE_ALT_ROW)
                else:
                    self.set_fill_color(*WHITE)
                self.rect(x, y_before, col_widths[i], row_h, "FD")
                self.set_xy(x + 1, y_before)
                self.multi_cell(col_widths[i] - 2, line_h, f"{cell}")
            self.set_y(y_before + row_h)
        self.ln(3)

    # ── Code block ────────────────────────────────────────────
    def code_block(self, code: str):
        if self.get_y() > self.h - 30:
            self.add_page()
        x0 = 22
        y0 = self.get_y()
        w = self.w - 44
        self.set_font("Courier", "", 8.5)
        lines = code.strip().split("\n")
        block_h = len(lines) * 4.5 + 6
        if y0 + block_h > self.h - 25:
            self.add_page()
            y0 = self.get_y()
        self.set_fill_color(42, 42, 50)
        self.rect(x0, y0, w, block_h, "F")
        self.set_text_color(220, 220, 220)
        self.set_y(y0 + 3)
        for line in lines:
            self.set_x(x0 + 4)
            self.cell(0, 4.5, line, new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(*BRAND_DARK)
        self.ln(4)

    def separator(self):
        self.ln(3)
        self.set_draw_color(*BRAND_GRAY)
        self.set_line_width(0.2)
        y = self.get_y()
        self.line(60, y, self.w - 60, y)
        self.ln(5)


def build_pdf() -> str:
    pdf = PlatformManualPDF()

    # ═══════════════════════════════════════════════════════════
    # COVER PAGE
    # ═══════════════════════════════════════════════════════════
    pdf.is_cover = True
    pdf.add_page()

    # Full-page purple gradient band
    pdf.set_fill_color(*BRAND_PURPLE)
    pdf.rect(0, 0, pdf.w, 120, "F")

    pdf.set_y(35)
    pdf.set_font("Helvetica", "B", 36)
    pdf.set_text_color(*WHITE)
    pdf.cell(0, 14, "AIOps Orchestration", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 14, "Platform", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)
    pdf.set_font("Helvetica", "", 16)
    pdf.cell(0, 8, "Complete Platform Manual", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_draw_color(*WHITE)
    pdf.set_line_width(0.5)
    pdf.line(65, pdf.get_y(), pdf.w - 65, pdf.get_y())
    pdf.ln(6)
    pdf.set_font("Helvetica", "I", 12)
    pdf.cell(0, 6, "Purplehornbill", align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_y(140)
    pdf.set_text_color(*BRAND_DARK)
    pdf.set_font("Helvetica", "", 11)
    details = [
        ("Document version", "1.0"),
        ("Platform version", "0.1.0"),
        ("Date", "May 2026"),
        ("Classification", "Customer-Facing  |  Confidential"),
    ]
    for label, val in details:
        pdf.set_x(55)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(40, 7, label + ":")
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(0, 7, val, new_x="LMARGIN", new_y="NEXT")

    pdf.set_y(200)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(*BRAND_GRAY)
    pdf.multi_cell(0, 5.5, (
        "This manual is the one-stop reference for the AIOps Orchestration Platform. "
        "It covers executive overview, platform concepts, dashboard operations, "
        "AI agents, connectors, security and compliance, technology stack, "
        "deployment, customization, API reference, EULA, FAQs, and troubleshooting.\n\n"
        "Intended audience: Executives, Project Managers, DevOps engineers, "
        "Security teams, Cloud Operations, Delivery Managers, and Developers."
    ), align="C")

    pdf.set_y(260)
    pdf.set_draw_color(*BORDER_PURPLE)
    pdf.set_line_width(0.4)
    pdf.line(20, 260, pdf.w - 20, 260)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(*BRAND_GRAY)
    pdf.ln(3)
    pdf.cell(0, 5, "Copyright 2026. All rights reserved. Proprietary and confidential.", align="C")

    pdf.is_cover = False

    # ═══════════════════════════════════════════════════════════
    # QUICK REFERENCE — "HOW TO USE THIS MANUAL"
    # ═══════════════════════════════════════════════════════════
    pdf.is_toc = True
    pdf.add_page()
    pdf.current_chapter = "How to Use This Manual"
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(*BRAND_PURPLE)
    pdf.cell(0, 12, "How to Use This Manual", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(*BRAND_DARK)
    pdf.multi_cell(0, 5.5, (
        "This manual is structured like a car owner's manual: read it cover to cover for "
        "a complete picture, or jump directly to the section you need using the table of "
        "contents on the following pages. Every chapter is self-contained."
    ))
    pdf.ln(4)

    pdf.styled_table(
        ["If you are...", "Start with...", "Then read..."],
        [
            ["CEO / Director / PM", "Ch 1 Executive Overview, Ch 3 Concepts, Ch 6 Dashboard Guide", "Ch 5 Functionality, Ch 18 FAQs"],
            ["DevOps / SRE / Cloud Ops", "Ch 5 Functionality, Ch 8 Agents, Ch 9 Connectors", "Ch 12 Deployment, Ch 14 Operations"],
            ["Security / Compliance", "Ch 10 Security & Compliance", "Ch 17 EULA, Compliance Appendices"],
            ["Internal Developer", "Ch 11 Tech Stack, Ch 13 Architecture, Ch 16 API", "Repository README, source code"],
            ["Delivery / Project Manager", "Ch 4 Personas, Customer Onboarding Docs", "Ch 12 Deployment, Ch 14 Operations"],
        ],
        [2, 3, 3],
    )
    pdf.ln(4)
    pdf.info_box("Companion Documents", (
        "This manual is the primary reference. Detailed runbooks are maintained "
        "separately:\n"
        "  - Deployment Runbook (docs/operations/deployment-runbook.md)\n"
        "  - Customer Onboarding Checklist (docs/operations/customer-onboarding.md)\n"
        "  - Sizing Guide (docs/operations/sizing-guide.md)\n"
        "  - Upgrade Guide (docs/operations/upgrade-guide.md)\n"
        "  - Connector Access Matrix (docs/operations/connector-access-matrix.md)"
    ))

    # ═══════════════════════════════════════════════════════════
    # TABLE OF CONTENTS (static, page nums filled after generation)
    # ═══════════════════════════════════════════════════════════
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(*BRAND_PURPLE)
    pdf.cell(0, 12, "Table of Contents", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)

    toc_items = [
        (0, "1.  Executive Overview"),
        (0, "2.  What Problems the Platform Solves"),
        (0, "3.  Platform Concepts for Everyone"),
        (0, "4.  Audience Personas & Responsibilities"),
        (0, "5.  Platform Functionality in Detail"),
        (0, "6.  Dashboard User Guide"),
        (0, "7.  Authentication, Roles & Permissions"),
        (0, "8.  AI Agents"),
        (0, "9.  Connectors & Integrations"),
        (0, "10. Security, Compliance & Governance"),
        (0, "11. Technology Stack in Detail"),
        (0, "12. Deployment Guide"),
        (0, "13. System Architecture"),
        (0, "14. Operations & Maintenance"),
        (0, "15. Customization & Configuration"),
        (0, "16. API Overview"),
        (0, "17. End User License Agreement (EULA)"),
        (0, "18. Frequently Asked Questions (FAQs)"),
        (0, "19. Troubleshooting"),
        (0, "20. Glossary"),
        (0, "21. Document History & Support"),
    ]
    for _lvl, title in toc_items:
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(*BRAND_DARK)
        y = pdf.get_y()
        pdf.set_x(25)
        pdf.cell(0, 7, title, new_x="LMARGIN", new_y="NEXT")
        # Dot leader line
        pdf.set_draw_color(200, 200, 200)
        pdf.set_line_width(0.1)
        pdf.set_dash_pattern(dash=1, gap=1.5)
        pdf.line(120, y + 5, pdf.w - 30, y + 5)
        pdf.set_dash_pattern()

    pdf.ln(6)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(*BRAND_GRAY)
    pdf.cell(0, 5, "Tip: Use the PDF bookmark panel for instant navigation to any section.", align="C")

    pdf.is_toc = False

    # ═══════════════════════════════════════════════════════════
    # CHAPTER 1 — EXECUTIVE OVERVIEW
    # ═══════════════════════════════════════════════════════════
    pdf.chapter_title("1", "Executive Overview")

    pdf.section_title("1.1", "What Is the AIOps Orchestration Platform?")
    pdf.body(
        "The AIOps Orchestration Platform is a security-first, AI-powered DevOps orchestration "
        "system. It connects to your existing tools (GitHub, Kubernetes, Prometheus, PagerDuty, "
        "Slack, cloud providers, and many others), understands how your services depend on each "
        "other, and uses specialized AI agents to recommend or execute operational actions -- "
        "with human approval when you want it."
    )
    pdf.body(
        "Think of it as a control center for intelligent automation: not a replacement for "
        "your engineers, but a force multiplier that handles repetitive diagnosis, suggests "
        "fixes, routes approvals, and leaves a tamper-evident audit trail of everything it did."
    )
    pdf.info_box("Brand Note",
        "The platform is marketed commercially as Purplehornbill. "
        "Public website and app URLs may use that brand. The codebase and technical "
        "name remain AIOps Orchestration Platform.")

    pdf.section_title("1.2", "Core Value Proposition")
    pdf.styled_table(
        ["Capability", "Business Outcome"],
        [
            ["8 specialized AI agents", "Faster incident response, safer deployments, cost visibility, security scanning"],
            ["Human-in-the-loop controls", "Automation without losing control: Advisory -> Supervised -> Autonomous"],
            ["31+ native connectors", "Works with tools you already use; no rip-and-replace"],
            ["Immutable audit log", "Defensible evidence for SOC 2, ISO 27001, GDPR, HIPAA programs"],
            ["Deploy anywhere", "Cloud SaaS, customer Kubernetes, on-premises, hybrid, or air-gapped"],
            ["Enterprise security", "Keycloak SSO, Vault secrets, OPA policies, MFA for privileged roles"],
        ],
        [2, 4],
    )

    pdf.section_title("1.3", "What the Platform Is Not")
    pdf.bullet("Not a monitoring tool replacement -- it integrates with Prometheus, Datadog, Grafana, etc.; it does not replace them.")
    pdf.bullet("Not an unmanaged 'auto-fix everything' bot -- default posture is Advisory (recommendations only).")
    pdf.bullet("Not a single black-box LLM chat -- actions flow through typed agents, policy engines (OPA), and approval queues.")
    pdf.bullet("Not only a web UI -- Slack approvals, REST API, and compliance APIs are first-class.")
    pdf.ln(2)

    pdf.section_title("1.4", "High-Level Architecture")
    pdf.body(
        "The platform consists of five major layers:"
    )
    pdf.styled_table(
        ["Layer", "Components"],
        [
            ["User interfaces", "Web Dashboard, Slack Bot, REST API clients"],
            ["API Gateway", "FastAPI service with middleware chain (auth, RBAC, audit, security headers)"],
            ["Agent Orchestrator", "LangGraph state machine: plan -> mode route -> recommend/approve/execute"],
            ["Connector Plugins", "31 typed integrations (GitHub, K8s, AWS, etc.) with TLS-only SDK"],
            ["Data & Identity", "PostgreSQL, Redis, Neo4j, Qdrant, Keycloak, Vault, OPA"],
        ],
        [2, 5],
    )

    pdf.section_title("1.5", "Two Applications")
    pdf.styled_table(
        ["Application", "Package", "Port (dev)", "Purpose"],
        [
            ["Operations Dashboard", "@aiops/web", "3000", "Day-to-day platform use: agents, connectors, approvals, audit"],
            ["Marketing Website", "@aiops/website", "3001", "Public product pages, pricing, solutions (Cloudflare Pages)"],
        ],
        [2, 2, 1, 4],
    )
    pdf.body("Operators and customers use the Dashboard. Prospects use the Website. They share UI components but are separate deployments.")

    # ═══════════════════════════════════════════════════════════
    # CHAPTER 2 — PROBLEMS SOLVED
    # ═══════════════════════════════════════════════════════════
    pdf.chapter_title("2", "What Problems the Platform Solves")

    pdf.section_title("2.1", "Operational Pain Points")
    pdf.styled_table(
        ["Pain Point", "How the Platform Helps"],
        [
            ["Alert fatigue and slow triage", "Monitoring agent correlates alerts with the knowledge graph (service dependencies)"],
            ["CI/CD failures blocking releases", "CI/CD agent diagnoses pipeline failures and proposes remediations"],
            ["Tribal knowledge in runbooks", "Knowledge graph captures dependencies; agents link incidents to blast radius"],
            ["Manual approval chaos", "Central approval queue in dashboard and Slack with separation-of-duties checks"],
            ["Audit requests before renewals", "Compliance dashboard + automated evidence collection and export"],
            ["LLM cost and prompt leakage", "LLM observability stores prompt hashes only; sanitization APIs available"],
        ],
        [3, 5],
    )

    pdf.section_title("2.2", "Outcomes by Role")
    pdf.styled_table(
        ["Role", "Typical Outcome"],
        [
            ["DevOps lead", "Shorter MTTR; staged automation trust curve"],
            ["Security leader", "Policy-gated execution, MFA, immutable logs, framework mappings"],
            ["Cloud ops manager", "Consistent connector-based integrations across AWS/GCP/Azure/K8s"],
            ["CEO / Director", "Measurable automation with governance -- not shadow IT scripts"],
            ["PM / Delivery", "Predictable onboarding: Advisory week 1 -> Supervised -> optional Autonomous"],
        ],
        [2, 5],
    )

    # ═══════════════════════════════════════════════════════════
    # CHAPTER 3 — CONCEPTS
    # ═══════════════════════════════════════════════════════════
    pdf.chapter_title("3", "Platform Concepts for Everyone")
    pdf.body(
        "This section explains terms you will see in the UI and documentation without "
        "assuming prior DevOps or AI knowledge."
    )

    pdf.section_title("3.1", "Agent")
    pdf.body(
        "An agent is a software worker with a specialty (e.g., 'CI/CD' or 'Monitoring'). "
        "Each agent connects to your tools via connectors, plans using an AI model, operates "
        "in one of three modes, and produces tasks that move through statuses like "
        "'awaiting approval' or 'completed'. Agents run structured tasks tied to events, "
        "not free-form chat."
    )

    pdf.section_title("3.2", "Agent Mode")
    pdf.styled_table(
        ["Mode", "Plain English", "Who Acts?"],
        [
            ["Advisory", "Here is what I would do.", "Humans execute; agent only recommends"],
            ["Supervised", "I will do it after you approve.", "Agent executes after approval in dashboard or Slack"],
            ["Autonomous", "I will do it if confidence is high enough.", "Agent executes automatically when policy allows"],
        ],
        [2, 3, 4],
    )
    pdf.tip_box("Best Practice",
        "Start all agents in Advisory for at least one week. Promote to Supervised in "
        "non-production first, then production only after security and DevOps sign-off.")

    pdf.section_title("3.3", "Connector")
    pdf.body(
        "A connector is a secure plugin that talks to one external system (GitHub, Kubernetes, "
        "Slack, etc.). Credentials are stored in Vault, not in the database in plaintext. "
        "Each connector supports health checks and actions (e.g., 'trigger workflow', 'list pods')."
    )

    pdf.section_title("3.4", "Knowledge Graph")
    pdf.body(
        "The knowledge graph is a map of your services and how they depend on each other "
        "(stored in Neo4j). When an incident hits 'checkout-api', the platform can show "
        "blast radius -- which other services might be affected."
    )

    pdf.section_title("3.5", "Approval")
    pdf.body(
        "An approval is a human decision on a pending agent action. Approvals can happen in "
        "the Approvals page or via Slack interactive messages. The platform enforces separation "
        "of duties: the person who requested an action should not be the same person who "
        "approves it (configurable via policy)."
    )

    pdf.section_title("3.6", "Audit Log")
    pdf.body(
        "The audit log is an append-only record of security-relevant events (logins, agent runs, "
        "connector executions, settings changes). Each entry is linked to the previous one with "
        "a cryptographic hash chain so tampering can be detected. Operators can view logs but "
        "cannot delete or edit them."
    )

    pdf.section_title("3.7", "Vault")
    pdf.body(
        "HashiCorp Vault is the secrets manager. The platform stores connector tokens and "
        "encryption keys there. In development, Vault runs in simplified 'dev mode'; in "
        "production, you initialize, unseal, and use AppRole authentication."
    )

    pdf.section_title("3.8", "Keycloak")
    pdf.body(
        "Keycloak is the identity provider. Users log in with username/password or enterprise "
        "SSO (SAML/OIDC). It issues tokens the API uses to know who you are and which role "
        "you have."
    )

    pdf.section_title("3.9", "OPA (Open Policy Agent)")
    pdf.body(
        "OPA is a policy engine that answers 'is this action allowed?' using Rego rules -- for "
        "example, 'viewers may only use GET APIs' or 'autonomous deploys to production require "
        "confidence >= 0.85'."
    )

    pdf.section_title("3.10", "Feature Gate / Module")
    pdf.body(
        "A feature gate turns major capabilities on or off per subscription tier (Starter, Pro, "
        "Enterprise) or per customer override -- for example, custom theming or the compliance "
        "dashboard."
    )

    # ═══════════════════════════════════════════════════════════
    # CHAPTER 4 — PERSONAS
    # ═══════════════════════════════════════════════════════════
    pdf.chapter_title("4", "Audience Personas & Responsibilities")

    pdf.section_title("4.1", "Role Matrix")
    pdf.styled_table(
        ["Platform Role", "Typical Job Titles", "Can Do", "Cannot Do"],
        [
            ["viewer", "Auditor, read-only stakeholder", "View dashboards, agents, audit, reports", "Create connectors, execute agents, change settings"],
            ["operator", "DevOps engineer, SRE", "Run agents, approve tasks, manage connectors", "Change security policies, promote modes, manage users"],
            ["admin", "Platform admin, DevOps lead", "User management, agent config, reports, most settings", "Change super-admin-only policies (residency, gates)"],
            ["super_admin", "Security architect, platform owner", "All settings incl. security, residency, retention, modules", "(full access)"],
        ],
        [1.5, 2, 3, 3],
    )

    pdf.section_title("4.2", "Default Development Users")
    pdf.styled_table(
        ["Username", "Password (dev only)", "Role", "MFA"],
        [
            ["superadmin", "SuperAdmin123!", "super_admin", "Required"],
            ["admin", "Admin123!", "admin", "Required"],
            ["operator", "Operator123!", "operator", "No"],
            ["viewer", "Viewer123!", "viewer", "No"],
        ],
        [2, 2.5, 2, 1],
    )
    pdf.warning_box("Security Warning", "Never use default passwords in production. Rotate immediately on any shared or deployed environment.")

    pdf.section_title("4.3", "Onboarding Effort")
    pdf.styled_table(
        ["Role", "POC Effort", "Production Effort"],
        [
            ["Platform / Infra engineer", "4-8 hours", "2-3 days"],
            ["DevOps lead", "2-4 hours", "1-2 days"],
            ["Security / compliance", "1-2 hours", "1-2 days"],
            ["IT admin (Slack, DNS, SSO)", "1 hour", "2-4 hours"],
        ],
        [3, 2, 2],
    )
    pdf.body("Ongoing maintenance: approximately 2-4 hours/month for upgrades, report review, and policy tuning.")

    # ═══════════════════════════════════════════════════════════
    # CHAPTER 5 — FUNCTIONALITY
    # ═══════════════════════════════════════════════════════════
    pdf.chapter_title("5", "Platform Functionality in Detail")

    pdf.section_title("5.1", "Functional Areas Map")
    pdf.styled_table(
        ["Area", "Description", "Primary UI / API"],
        [
            ["Agent orchestration", "Create, start, stop agents; submit tasks; approve/reject; promote modes", "/agents, /approvals, /api/v1/agents"],
            ["Connectors", "Register integrations, test health, execute actions", "/connectors, /api/v1/connectors"],
            ["Knowledge graph", "Service map, dependencies, incidents, blast radius", "/knowledge-graph, /api/v1/knowledge-graph"],
            ["Activity feed", "Real-time operational events", "/activity, WebSocket"],
            ["LLM observability", "Token/cost summary; prompt access auditing", "/llm, /api/v1/llm"],
            ["Reporting", "Agent activity, confidence, compliance reports", "/reports, /api/v1/reports"],
            ["Audit", "Immutable log + chain verification", "/audit, /api/v1/audit"],
            ["Compliance", "Framework dashboards, DSR, retention, residency, evidence", "/compliance, /api/v1/compliance"],
            ["Classification", "Data classification and PII masking", "/api/v1/classification"],
            ["Enterprise", "SSO, theming, modules, fine-tuning jobs", "/settings, /api/v1/enterprise"],
            ["Slack bot", "Events and slash commands", "/api/v1/slack"],
        ],
        [2, 4, 3],
    )

    pdf.section_title("5.2", "Agent Orchestration Workflow")
    pdf.numbered_item(1, "Event or manual task -- CI failure webhook, operator-created task, or scheduled check.")
    pdf.numbered_item(2, "Planning -- Orchestrator (LangGraph) builds a plan using agent type and connector capabilities.")
    pdf.numbered_item(3, "Mode routing -- Advisory: recommendation only; Supervised: await approval; Autonomous: confidence check.")
    pdf.numbered_item(4, "Policy check -- OPA and RBAC validate actor, environment, and agent mode.")
    pdf.numbered_item(5, "Execution -- Connector SDK calls external APIs (TLS 1.2+ required).")
    pdf.numbered_item(6, "Audit -- Every step writes to immutable audit log; LLM calls log cost and prompt hash.")
    pdf.numbered_item(7, "Knowledge graph update -- Incidents and dependencies updated when relevant.")
    pdf.ln(3)

    pdf.section_title("5.3", "Confidence Scoring")
    pdf.body(
        "Before autonomous execution (especially in production), the platform computes a "
        "confidence score using: environment (production vs staging), task complexity, "
        "connector health, and data classification penalties. If confidence is below "
        "threshold (e.g. 0.85 for production autonomous actions per OPA policy), the task "
        "falls back to 'approval required'."
    )

    pdf.section_title("5.4", "Compliance Automation")
    pdf.styled_table(
        ["Feature", "Purpose"],
        [
            ["Compliance dashboard", "SOC 2, ISO 27001, GDPR, HIPAA control status at a glance"],
            ["Evidence catalog", "Collect and export artifacts for auditors"],
            ["DSR (GDPR)", "Access, erasure, portability request workflows"],
            ["Retention engine", "Configurable data retention with scheduled jobs"],
            ["Data residency", "EU, on-prem, or air-gapped profiles"],
            ["SoD check API", "Validate requester != approver programmatically"],
            ["Prompt sanitization", "Redact sensitive content before LLM calls"],
        ],
        [2, 5],
    )

    pdf.section_title("5.5", "Fine-Tuning (Enterprise)")
    pdf.body(
        "Per-customer LoRA fine-tuning jobs train adapters on isolated data (no cross-tenant "
        "training). Jobs progress: queued -> preparing -> training -> evaluating -> completed / "
        "failed. Managed via /api/v1/enterprise/fine-tuning/jobs. Requires Enterprise tier."
    )

    pdf.section_title("5.6", "Subscription Tiers")
    pdf.styled_table(
        ["Tier", "Price", "Agents", "Connectors", "Modes", "Deployment"],
        [
            ["Starter", "$499/mo", "Up to 3", "10", "Advisory only", "Cloud"],
            ["Pro", "$1,499/mo", "All 8", "31+", "Advisory + Supervised", "Cloud or hybrid"],
            ["Enterprise", "Custom", "All 8", "31+ + custom", "+ Autonomous", "On-prem / air-gapped, SSO"],
        ],
        [1.5, 1.2, 1, 1.3, 2, 2.5],
    )

    # ═══════════════════════════════════════════════════════════
    # CHAPTER 6 — DASHBOARD USER GUIDE
    # ═══════════════════════════════════════════════════════════
    pdf.chapter_title("6", "Dashboard User Guide")
    pdf.body(
        "This section is written for operators who are not developers. Paths are relative "
        "to the dashboard base URL (e.g. https://app.yourcompany.com)."
    )

    pdf.section_title("6.1", "Logging In")
    pdf.numbered_item(1, "Open the dashboard URL provided by your administrator.")
    pdf.numbered_item(2, "Enter credentials (or click SSO if configured).")
    pdf.numbered_item(3, "If your role requires MFA (admin, super_admin), complete the TOTP step.")
    pdf.numbered_item(4, "First-time deployments may show a setup wizard before landing on the dashboard.")
    pdf.ln(2)

    pdf.section_title("6.2", "Home Dashboard (/dashboard)")
    pdf.body("Shows high-level health: agent status, recent activity, key metrics. Viewers and above can access.")
    pdf.subsection_title("What to look for daily:")
    pdf.bullet("Agents in 'failed' or stuck 'awaiting_approval' states")
    pdf.bullet("Connector health failures (red indicators on /connectors)")
    pdf.bullet("Spike in LLM cost on /llm (if enabled)")
    pdf.ln(2)

    pdf.section_title("6.3", "Agents (/agents)")
    pdf.styled_table(
        ["Action", "Who Can Do It", "Steps"],
        [
            ["View agents", "viewer+", "Open /agents, click an agent"],
            ["Start/stop agent", "admin+", "Agent detail page -> Start/Stop button"],
            ["Create task", "operator+", "Agent detail -> New task"],
            ["Approve task", "operator+", "See Approvals section below"],
            ["Promote mode", "admin+", "Agent detail -> Promotion panel"],
        ],
        [2, 2, 4],
    )

    pdf.section_title("6.4", "Connectors (/connectors)")
    pdf.styled_table(
        ["Action", "Who Can Do It", "Steps"],
        [
            ["List connectors", "operator+", "Open /connectors"],
            ["Add connector", "operator+", "/connectors/new wizard: pick type -> credentials -> test"],
            ["Test health", "operator+", "Connector row -> Test button"],
            ["Edit settings", "operator+", "/connectors/[id]/settings"],
        ],
        [2, 2, 4],
    )
    pdf.info_box("Important", "Credentials are sent to the API and stored in Vault. You will not see the secret again in plain text after save.")

    pdf.section_title("6.5", "Approvals (/approvals)")
    pdf.numbered_item(1, "Open Approvals.")
    pdf.numbered_item(2, "Read the proposed action, affected services, and confidence score.")
    pdf.numbered_item(3, "Click Approve or Reject.")
    pdf.numbered_item(4, "Optionally complete the same action in Slack if the bot is installed.")
    pdf.ln(2)
    pdf.warning_box("Separation of Duties", "If approval fails with 'separation of duties' error, another team member must approve.")

    pdf.section_title("6.6", "Activity (/activity)")
    pdf.body("Live feed of platform events. Supports WebSocket for near-real-time updates. Useful for war rooms during incidents.")

    pdf.section_title("6.7", "Knowledge Graph (/knowledge-graph)")
    pdf.body("Visual map of services and dependencies. After onboarding, your admin should seed the graph. Use during incidents to see impact of a failing service.")

    pdf.section_title("6.8", "Reports (/reports)")
    pdf.styled_table(
        ["Report", "Audience", "Use"],
        [
            ["Agent activity", "viewer+", "Who ran what, when"],
            ["Confidence distribution", "viewer+", "How often agents needed approval"],
            ["Compliance", "admin+", "Export-friendly compliance summary"],
        ],
        [2, 1.5, 4],
    )

    pdf.section_title("6.9", "LLM Observability (/llm)")
    pdf.body("Shows token usage and estimated cost. Prompt text is not stored -- only hashes. Admins can request prompt access via audited workflow at /llm/prompts.")

    pdf.section_title("6.10", "Audit (/audit)")
    pdf.body("Search and filter security events. Use 'Verify chain' to confirm log integrity before audits.")

    pdf.section_title("6.11", "Settings (/settings)")
    pdf.styled_table(
        ["Page", "Min Role", "Purpose"],
        [
            ["General", "admin", "Organization name, locale"],
            ["Security", "super_admin (edit)", "Password policies, session limits"],
            ["Theme", "admin", "Logo, colors (Enterprise)"],
            ["Features", "super_admin", "Enable/disable modules"],
            ["Residency", "super_admin", "Data location profile"],
            ["Retention", "super_admin", "How long data is kept"],
            ["Notifications", "admin", "Email/Slack routing"],
            ["API keys", "admin", "Service account keys"],
            ["Users", "admin", "Invite, assign roles"],
            ["Organization", "admin", "Teams structure"],
        ],
        [2, 2, 4],
    )

    # ═══════════════════════════════════════════════════════════
    # CHAPTER 7 — AUTH
    # ═══════════════════════════════════════════════════════════
    pdf.chapter_title("7", "Authentication, Roles & Permissions")

    pdf.section_title("7.1", "Authentication Flow")
    pdf.numbered_item(1, "User submits credentials to /api/v1/auth/login (or SSO redirect).")
    pdf.numbered_item(2, "Keycloak validates and returns JWT access/refresh tokens.")
    pdf.numbered_item(3, "API Gateway validates JWT on each request (JWKS from Keycloak).")
    pdf.numbered_item(4, "Session stored in Redis (idle timeout 30 min; max session 10 hrs; max 3 concurrent).")
    pdf.ln(2)

    pdf.section_title("7.2", "Role Hierarchy")
    pdf.body("viewer  <  operator  <  admin  <  super_admin")
    pdf.body("Higher roles inherit lower-role capabilities in the UI. API checks use granular permissions.")

    pdf.section_title("7.3", "Permissions by Role")
    pdf.styled_table(
        ["Permission", "viewer", "operator", "admin", "super_admin"],
        [
            ["agent:view", "Yes", "Yes", "Yes", "Yes"],
            ["agent:execute", "", "Yes", "Yes", "Yes"],
            ["agent:approve", "", "Yes", "Yes", "Yes"],
            ["agent:promote", "", "", "Yes", "Yes"],
            ["connector:create", "", "", "Yes", "Yes"],
            ["connector:execute", "", "Yes", "Yes", "Yes"],
            ["report:export", "", "", "Yes", "Yes"],
            ["settings:manage", "", "", "Yes", "Yes"],
            ["pii:mask", "", "", "Yes", "Yes"],
            ["knowledge_graph:write", "", "", "Yes", "Yes"],
        ],
        [3, 1, 1, 1, 1],
    )

    pdf.section_title("7.4", "MFA Policy")
    pdf.body("Browser authentication flow 'browser-with-mfa' applies conditional OTP for super_admin and admin roles. Operators and viewers may use password-only depending on realm configuration.")

    pdf.section_title("7.5", "Enterprise SSO")
    pdf.body("Enterprise customers configure SAML/OIDC in Keycloak and via /api/v1/enterprise/sso/*. Feature gate: sso_saml (Enterprise tier).")

    pdf.section_title("7.6", "ABAC (Attribute-Based Access Control)")
    pdf.body("Beyond roles, the platform can evaluate attributes (clearance level, department, connector scope) via /api/v1/permissions/abac/check. Used for regulated environments.")

    # ═══════════════════════════════════════════════════════════
    # CHAPTER 8 — AI AGENTS
    # ═══════════════════════════════════════════════════════════
    pdf.chapter_title("8", "AI Agents")

    pdf.section_title("8.1", "Agent Catalog")
    pdf.styled_table(
        ["Agent Type", "ID", "Primary Responsibilities", "Typical Connectors"],
        [
            ["CI/CD", "cicd", "Pipeline failures, workflow dispatch, deployment coordination", "GitHub, Bitbucket, Jenkins, ArgoCD, CircleCI"],
            ["Monitoring", "monitoring", "Alert correlation, incident triage", "Prometheus, Datadog, Grafana, PagerDuty, OpsGenie, New Relic"],
            ["Infrastructure", "infrastructure", "Provisioning, scaling, drift remediation", "AWS, GCP, Azure, Terraform, K8s, Pulumi"],
            ["Security", "security", "Vulnerability scans, policy checks", "Trivy, Snyk, SonarQube, Vault-external"],
            ["Cost", "cost", "Spend analysis, rightsizing hints", "AWS, GCP, Azure, Kubecost"],
            ["Documentation", "documentation", "Runbooks, postmortems, wiki updates", "Confluence, Notion, Jira, Linear"],
            ["Testing", "testing", "Quality gates, test orchestration", "SonarQube, Jira, Linear"],
            ["Release", "release", "Release trains, GitOps sync, rollbacks", "ArgoCD, Flux, Spinnaker, Jenkins"],
        ],
        [1.5, 1.2, 3, 3],
    )

    pdf.section_title("8.2", "Task Lifecycle")
    pdf.styled_table(
        ["Status", "Meaning"],
        [
            ["pending", "Created, not yet started"],
            ["planning", "Agent building plan"],
            ["recommending", "Advisory output ready"],
            ["awaiting_approval", "Needs human decision"],
            ["executing", "Running connector actions"],
            ["completed", "Success"],
            ["failed", "Error (see audit log)"],
            ["rejected", "Human rejected the proposed action"],
        ],
        [2, 5],
    )

    pdf.section_title("8.3", "Mode Promotion")
    pdf.body("Promotion from Advisory -> Supervised -> Autonomous requires sufficient successful tasks, admin initiation, and OPA rules for the target environment.")
    pdf.subsection_title("Recommended Calendar")
    pdf.styled_table(
        ["Week", "Mode", "Environment"],
        [
            ["1", "Advisory", "All environments"],
            ["2-3", "Supervised", "Staging"],
            ["4+", "Supervised -> Autonomous (optional)", "Production after sign-off"],
        ],
        [1, 3, 3],
    )

    pdf.section_title("8.4", "Running the Demo Scenario")
    pdf.body("Validate end-to-end behavior without production risk:")
    pdf.code_block("uv run python scripts/demo_e2e_cicd_flow.py")
    pdf.body("Expected: simulated CI failure -> CI/CD agent recommends fix -> operator approves -> knowledge graph updated.")

    # ═══════════════════════════════════════════════════════════
    # CHAPTER 9 — CONNECTORS
    # ═══════════════════════════════════════════════════════════
    pdf.chapter_title("9", "Connectors & Integrations")

    pdf.section_title("9.1", "Connector Registry (31 Types)")
    pdf.subsection_title("Phase 1 (Core)")
    pdf.body("github, kubernetes, prometheus, pagerduty, slack")
    pdf.subsection_title("Phase 2 (Extended)")
    pdf.body("bitbucket, aws, gcp, azure, terraform, datadog, grafana, opsgenie, jira, linear, argocd, jenkins, trivy, vault-external")
    pdf.subsection_title("Phase 3 (Advanced)")
    pdf.body("pulumi, flux, circleci, snyk, confluence, notion, kubecost, sonarqube, teams, spinnaker, newrelic")
    pdf.ln(2)
    pdf.info_box("GitLab Note", "Some onboarding documents mention GitLab; the current registry uses Bitbucket as the alternate Git host. Contact support for GitLab roadmap.")

    pdf.section_title("9.2", "Connector Contract")
    pdf.body("Every connector implements these methods:")
    pdf.bullet("authenticate() -- Validate credentials")
    pdf.bullet("health_check() -- Liveness for dashboard status")
    pdf.bullet("list_capabilities() -- Actions the agent may invoke")
    pdf.bullet("execute(action, params) -- Perform work")
    pdf.bullet("subscribe_events() (optional) -- Webhooks")
    pdf.ln(2)
    pdf.warning_box("Security Rule", "TLS 1.2+ is mandatory. Plaintext endpoints are rejected at SDK initialization.")

    pdf.section_title("9.3", "Slack Dual Integration")
    pdf.styled_table(
        ["Mechanism", "Purpose"],
        [
            ["Slack connector", "Agent actions (post messages, etc.)"],
            ["Slack bot API", "/api/v1/slack/events + /commands for Events API and slash commands"],
        ],
        [2, 5],
    )
    pdf.body("Configure SLACK_SIGNING_SECRET and SLACK_BOT_TOKEN in environment secrets.")

    pdf.section_title("9.4", "Credential Guidance")
    pdf.body("See the Connector Access Matrix (docs/operations/connector-access-matrix.md) for minimum OAuth scopes, PAT permissions, and which agents use each connector.")
    pdf.tip_box("Principle of Least Privilege", "Create dedicated service accounts per connector. Namespace-scope Kubernetes tokens. Use fine-grained GitHub PATs.")

    # ═══════════════════════════════════════════════════════════
    # CHAPTER 10 — SECURITY
    # ═══════════════════════════════════════════════════════════
    pdf.chapter_title("10", "Security, Compliance & Governance")

    pdf.section_title("10.1", "Security Layers (Defense in Depth)")
    pdf.styled_table(
        ["Layer", "Control"],
        [
            ["Transport", "TLS everywhere; optional make up-secure dev stack with Traefik"],
            ["Identity", "Keycloak OIDC, MFA for privileged roles"],
            ["Authorization", "JWT + OPA Rego + RBAC fallback"],
            ["Secrets", "Vault KV v2 + Transit encryption (tenant-key)"],
            ["Audit", "Append-only PostgreSQL + SHA-256 hash chain"],
            ["LLM", "Prompt hashing, sanitization API, LiteLLM callbacks"],
            ["Runtime", "Optional Falco rules (shell in container, Vault token misuse)"],
            ["Network", "Kubernetes default-deny NetworkPolicies"],
            ["Application", "Security headers (CSP, HSTS, X-Frame-Options) on all responses"],
        ],
        [1.5, 6],
    )

    pdf.section_title("10.2", "Immutable Audit Log")
    pdf.bullet("Table audit_log has triggers that reject UPDATE and DELETE")
    pdf.bullet("Each event includes hash of previous event (SHA-256 chain)")
    pdf.bullet("Verify integrity: GET /api/v1/audit/verify")
    pdf.ln(2)

    pdf.section_title("10.3", "OPA Policies")
    pdf.styled_table(
        ["Policy File", "Package", "Governs"],
        [
            ["policies/opa/api_authz.rego", "aiops.authz", "REST method + path by role"],
            ["policies/opa/agent_authz.rego", "aiops.agent_authz", "Agent mode + production confidence"],
            ["policies/opa/abac.rego", "aiops.abac", "Clearance and scope"],
            ["policies/opa/separation_of_duties.rego", "aiops.sod", "Approver != requester"],
        ],
        [3, 2, 3],
    )

    pdf.section_title("10.4", "Compliance Frameworks")
    pdf.styled_table(
        ["Framework", "Documentation Reference"],
        [
            ["SOC 2", "docs/compliance/soc2-controls.md"],
            ["ISO 27001", "docs/compliance/iso27001-controls.md"],
            ["GDPR", "docs/compliance/gdpr-controls.md"],
            ["HIPAA", "docs/compliance/hipaa-controls.md"],
            ["Evidence Catalog", "docs/compliance/evidence-catalog.md"],
            ["Pentest Readiness", "docs/compliance/pentest-readiness.md"],
        ],
        [2, 5],
    )

    pdf.section_title("10.5", "Data Classification & PII")
    pdf.body("Classification levels from PUBLIC through RESTRICTED affect agent behavior and ABAC. PII masking API: POST /api/v1/classification/mask-pii.")

    # ═══════════════════════════════════════════════════════════
    # CHAPTER 11 — TECH STACK
    # ═══════════════════════════════════════════════════════════
    pdf.chapter_title("11", "Technology Stack in Detail")

    pdf.section_title("11.1", "Stack Summary")
    pdf.styled_table(
        ["Layer", "Technology", "Version", "Role"],
        [
            ["Monorepo", "pnpm + Turborepo", "pnpm 9.15, Turbo 2.3", "JS/TS build orchestration"],
            ["Python workspace", "uv", "--", "Python deps, sync, run"],
            ["Frontend", "Next.js", "15", "App Router dashboard + static website"],
            ["UI", "React, Tailwind, Shadcn", "React 19, TW v4", "Components and design system"],
            ["API", "FastAPI", "--", "REST + WebSocket gateway"],
            ["ORM", "SQLAlchemy + Alembic", "2.0", "PostgreSQL models and migrations"],
            ["Agents", "LangGraph", "--", "State machine for agent tasks"],
            ["Auth", "Keycloak", "24.0", "OIDC, SAML, MFA flows"],
            ["Secrets", "HashiCorp Vault", "1.17", "KV, Transit, AppRole"],
            ["Policy", "OPA", "custom image", "Rego evaluation"],
            ["Primary DB", "PostgreSQL", "16", "Agents, audit, sessions"],
            ["Cache", "Redis", "7", "Session store"],
            ["Graph DB", "Neo4j", "5 community", "Knowledge graph"],
            ["Vector DB", "Qdrant", "1.12.5", "Future RAG (Phase 2+)"],
            ["LLM routing", "LiteLLM", "--", "Multi-provider LLM abstraction"],
            ["CI", "GitHub Actions", "--", "Ruff, pytest, Semgrep, Trivy"],
            ["Containers", "Docker / Helm", "K8s 1.27+", "Dev and production deployment"],
        ],
        [1.5, 2, 1.5, 3],
    )

    pdf.section_title("11.2", "Monorepo Structure")
    pdf.code_block(
        "aiops-platform/\n"
        "+-- apps/\n"
        "|   +-- web/              # Operations dashboard\n"
        "|   +-- website/          # Marketing site\n"
        "+-- packages/\n"
        "|   +-- shared-types/     # TypeScript types\n"
        "|   +-- ui/               # Shared components\n"
        "|   +-- theme/            # Brand tokens\n"
        "|   +-- shared-python/    # Python shared (auth, audit, vault)\n"
        "+-- services/\n"
        "|   +-- api-gateway/      # Deployed FastAPI service\n"
        "|   +-- connectors/       # 31 connector plugins (library)\n"
        "|   +-- orchestrator/     # LangGraph runtime (library)\n"
        "|   +-- fine-tuning/      # Training pipeline (library)\n"
        "+-- infra/                # Compose, Helm, Keycloak, Vault\n"
        "+-- policies/             # OPA, Falco, NetworkPolicy\n"
        "+-- docs/                 # Operations, compliance\n"
        "+-- scripts/              # Seeds, demo, load tests"
    )
    pdf.info_box("Architecture Note", "orchestrator, connectors, and fine-tuning are Python libraries embedded in the API Gateway, not separate microservices.")

    pdf.section_title("11.3", "Database Migrations")
    pdf.styled_table(
        ["Migration", "Creates"],
        [
            ["001_initial_audit_and_llm_schema", "audit_log (append-only triggers), llm_interactions"],
            ["002_phase1_core_schema", "connectors, agents, agent_tasks, activity_events, sessions"],
        ],
        [3, 5],
    )
    pdf.body("Run migrations: make migrate")

    pdf.section_title("11.4", "CI/CD Pipeline")
    pdf.styled_table(
        ["Job", "Tool", "Scope"],
        [
            ["python", "Ruff + pytest", "services/, packages/"],
            ["semgrep", "Semgrep SAST", "Python, TypeScript, Docker, OWASP"],
            ["node", "pnpm typecheck + build", "@aiops/web"],
            ["trivy", "Container scan", "api-gateway image CRITICAL/HIGH"],
            ["compose-validate", "docker compose config", "base + secure overlays"],
        ],
        [2, 2, 4],
    )

    # ═══════════════════════════════════════════════════════════
    # CHAPTER 12 — DEPLOYMENT
    # ═══════════════════════════════════════════════════════════
    pdf.chapter_title("12", "Deployment Guide")

    pdf.section_title("12.1", "Deployment Modes Comparison")
    pdf.styled_table(
        ["Mode", "Best For", "Duration", "HA", "Notes"],
        [
            ["Docker Compose", "POC, lab, single-team eval", "1-2 days", "Single VM", "make up or install-compose.sh"],
            ["Helm / Kubernetes", "Production, regulated customers", "1-2 weeks", "Multi-node", "Profiles: on-prem, AWS, air-gapped"],
            ["Air-gapped", "Defense, finance, isolated", "Weeks", "On-prem + Harbor", "No LLM egress; local vLLM optional"],
        ],
        [1.5, 2, 1, 1, 3],
    )

    pdf.section_title("12.2", "Prerequisites")
    pdf.styled_table(
        ["Requirement", "Compose POC", "Kubernetes Production"],
        [
            ["Compute", "8 vCPU, 32 GB RAM, 100 GB SSD", "See sizing guide"],
            ["Docker", "24+ with Compose v2", "--"],
            ["Kubernetes", "--", "1.27+, StorageClass, Ingress"],
            ["DNS + TLS", "Recommended", "Required"],
            ["LLM access", "Outbound HTTPS", "Or local GPU (air-gap)"],
        ],
        [2, 3, 3],
    )

    pdf.section_title("12.3", "Option A: Docker Compose (Evaluation)")
    pdf.subsection_title("Step 1: Install Dependencies")
    pdf.code_block("make install\ncp .env.example .env\n# Edit .env for your environment")

    pdf.subsection_title("Step 2: Start Stack")
    pdf.code_block("make up\n# Or with TLS:\nmake up-secure\n# Or full installer with seeds:\n./infra/scripts/install-compose.sh --seed-agents --seed-graph")

    pdf.subsection_title("Step 3: Migrate Database")
    pdf.code_block("make migrate")

    pdf.subsection_title("Step 4: Start Development Servers")
    pdf.code_block("# Terminal 1 -- API\nmake dev-api\n\n# Terminal 2 -- Web dashboard\nmake dev-web")

    pdf.subsection_title("Step 5: Verify")
    pdf.code_block('curl -s http://localhost:8000/health | jq .\ncurl -s http://localhost:8000/ready | jq .')
    pdf.body("Open dashboard: http://localhost:3000")

    pdf.subsection_title("Default Service URLs")
    pdf.styled_table(
        ["Service", "URL"],
        [
            ["API", "http://localhost:8000"],
            ["Dashboard", "http://localhost:3000"],
            ["Keycloak", "http://localhost:8080"],
            ["Vault", "http://localhost:8200"],
            ["PostgreSQL", "localhost:5432"],
            ["Redis", "localhost:6379"],
            ["Neo4j Browser", "http://localhost:7474"],
            ["Qdrant", "http://localhost:6333"],
        ],
        [2, 5],
    )

    pdf.section_title("12.4", "Option B: Helm (Production)")
    pdf.subsection_title("On-Premises Install")
    pdf.code_block(
        "helm install aiops-platform ./infra/helm/aiops-platform \\\n"
        "  -f infra/helm/aiops-platform/values.yaml \\\n"
        "  -f infra/helm/aiops-platform/values-onprem.yaml \\\n"
        '  --set ingress.host=aiops.internal.example.com \\\n'
        '  --set postgres.auth.password="$(openssl rand -base64 24)" \\\n'
        "  -n aiops --create-namespace"
    )
    pdf.subsection_title("AWS / EKS Install")
    pdf.code_block(
        "helm install aiops-platform ./infra/helm/aiops-platform \\\n"
        "  -f infra/helm/aiops-platform/values-aws.yaml \\\n"
        '  --set ingress.host=aiops.example.com \\\n'
        '  --set postgres.external.host="<rds-endpoint>" \\\n'
        '  --set redis.external.host="<elasticache-endpoint>" \\\n'
        "  -n aiops --create-namespace"
    )
    pdf.subsection_title("Upgrade & Rollback")
    pdf.code_block("helm upgrade aiops-platform ./infra/helm/aiops-platform -f ... -n aiops\nhelm rollback aiops-platform 1 -n aiops\nhelm uninstall aiops-platform -n aiops")

    pdf.section_title("12.5", "Environment Variables Reference")
    pdf.styled_table(
        ["Variable", "Description"],
        [
            ["API_HOST, API_PORT, API_ENV, API_DEBUG", "API server binding and mode"],
            ["CORS_ORIGINS", "Allowed browser origins"],
            ["DATABASE_URL, DATABASE_SSL_MODE", "PostgreSQL connection"],
            ["REDIS_URL", "Session store"],
            ["KEYCLOAK_URL, KEYCLOAK_REALM, KEYCLOAK_CLIENT_*", "OIDC identity provider"],
            ["VAULT_ADDR, VAULT_TOKEN, VAULT_TRANSIT_KEY", "HashiCorp Vault"],
            ["SLACK_SIGNING_SECRET, SLACK_BOT_TOKEN", "Slack bot integration"],
            ["NEXT_PUBLIC_API_URL, NEXT_PUBLIC_KEYCLOAK_*", "Frontend environment"],
            ["NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD", "Knowledge graph database"],
            ["OPA_URL", "Policy engine endpoint"],
            ["FORCE_HTTPS", "Enforce HTTPS redirects in production"],
        ],
        [3, 5],
    )

    pdf.section_title("12.6", "Production Hardening Checklist")
    pdf.checklist("Replace all default passwords and dev Vault token")
    pdf.checklist("Enable Vault HA and auto-unseal (cloud KMS)")
    pdf.checklist("Configure real TLS certificates (not dev self-signed)")
    pdf.checklist("Restrict Keycloak admin console access")
    pdf.checklist("Enable networkPolicy.defaultDeny and Falco in Helm values")
    pdf.checklist("Set featureGates per contract tier")
    pdf.checklist("Disable API_DEBUG")
    pdf.checklist("Configure backup for PostgreSQL and Neo4j PVCs")
    pdf.checklist("Document RTO/RPO with customer")
    pdf.ln(2)

    # ═══════════════════════════════════════════════════════════
    # CHAPTER 13 — ARCHITECTURE
    # ═══════════════════════════════════════════════════════════
    pdf.chapter_title("13", "System Architecture")

    pdf.section_title("13.1", "Request Path (Authenticated API Call)")
    pdf.numbered_item(1, "Browser sends JWT to API Gateway.")
    pdf.numbered_item(2, "AuthMiddleware validates JWT against Keycloak JWKS.")
    pdf.numbered_item(3, "SessionMiddleware loads Redis session.")
    pdf.numbered_item(4, "RBACMiddleware queries OPA (fallback: in-code permission map).")
    pdf.numbered_item(5, "AuditMiddleware records request/response metadata.")
    pdf.numbered_item(6, "Router handler executes business logic.")
    pdf.numbered_item(7, "Optional: AgentRuntime invokes LangGraph -> connectors.")
    pdf.numbered_item(8, "Response returned with security headers.")
    pdf.ln(2)

    pdf.section_title("13.2", "Middleware Order")
    pdf.body("Order is significant (first added = outermost):")
    pdf.styled_table(
        ["#", "Middleware", "Purpose"],
        [
            ["1", "SecurityHeadersMiddleware", "CSP, HSTS, X-Frame-Options"],
            ["2", "SanitizedLoggingMiddleware", "Log redaction"],
            ["3", "AuditMiddleware", "Append-only audit events"],
            ["4", "SessionMiddleware", "Redis session management"],
            ["5", "RBACMiddleware", "OPA + RBAC fallback"],
            ["6", "AuthMiddleware", "JWT verification (Keycloak JWKS)"],
            ["7", "CORSMiddleware", "Cross-origin policy"],
        ],
        [0.5, 3, 4],
    )

    pdf.section_title("13.3", "Data Flows")
    pdf.styled_table(
        ["Data", "Store", "Retention"],
        [
            ["Audit events", "PostgreSQL", "Per retention policy"],
            ["Agent tasks", "PostgreSQL", "Per retention policy"],
            ["Sessions", "Redis", "TTL-based (30 min idle)"],
            ["Service graph", "Neo4j", "Long-lived; customer-managed"],
            ["Embeddings (future)", "Qdrant", "Per retention policy"],
            ["Connector secrets", "Vault", "Customer-controlled rotation"],
            ["LLM prompts", "Not stored (hash only)", "--"],
        ],
        [2, 2.5, 3],
    )

    pdf.section_title("13.4", "Network Topology (Kubernetes)")
    pdf.bullet("Ingress -> web + api-gateway Services")
    pdf.bullet("default-deny NetworkPolicy with explicit allows")
    pdf.bullet("Internal only: Postgres, Redis, Neo4j, Vault, Keycloak, OPA")
    pdf.bullet("Egress to customer SaaS APIs and LLM endpoints (unless air-gapped)")
    pdf.ln(2)

    # ═══════════════════════════════════════════════════════════
    # CHAPTER 14 — OPERATIONS
    # ═══════════════════════════════════════════════════════════
    pdf.chapter_title("14", "Operations & Maintenance")

    pdf.section_title("14.1", "Health Checks")
    pdf.styled_table(
        ["Endpoint", "Type", "Checks"],
        [
            ["GET /health", "Liveness", "Process up"],
            ["GET /ready", "Readiness", "Database + Vault reachable"],
        ],
        [2, 2, 4],
    )
    pdf.body("Use these for Kubernetes probes and load balancer health checks.")

    pdf.section_title("14.2", "Backup & Restore")
    pdf.styled_table(
        ["Component", "Backup Approach"],
        [
            ["PostgreSQL", "Volume snapshots or pg_dump; audit log is compliance-critical"],
            ["Neo4j", "Volume snapshot or neo4j-admin backup"],
            ["Vault", "Raft snapshot + unseal key ceremony (production)"],
            ["Redis", "Ephemeral sessions -- rebuild acceptable"],
        ],
        [2, 6],
    )

    pdf.section_title("14.3", "Monitoring the Platform")
    pdf.body("Helm values.yaml includes optional monitoring.enabled (off by default). Customers typically scrape: API /health and /ready, Postgres/Redis/Neo4j exporter sidecars, Keycloak and Vault health endpoints.")

    pdf.section_title("14.4", "Load Testing")
    pdf.code_block("# k6 smoke test (25 VUs peak)\nk6 run scripts/loadtest/k6-smoke.js\n\n# Locust (interactive UI on :8089)\nlocust -f scripts/loadtest/locustfile.py --host http://localhost:8000")

    pdf.section_title("14.5", "Routine Maintenance Calendar")
    pdf.styled_table(
        ["Frequency", "Task"],
        [
            ["Weekly", "Review approval queue patterns; connector health"],
            ["Monthly", "Agent activity report; LLM cost; policy tune"],
            ["Quarterly", "Access review; rotate connector credentials"],
            ["Per release", "helm upgrade + Alembic migrate + smoke tests"],
        ],
        [2, 6],
    )

    # ═══════════════════════════════════════════════════════════
    # CHAPTER 15 — CUSTOMIZATION
    # ═══════════════════════════════════════════════════════════
    pdf.chapter_title("15", "Customization & Configuration")

    pdf.section_title("15.1", "Branding & Theme (Enterprise)")
    pdf.body("API: GET/PUT /api/v1/enterprise/theme    UI: /settings/theme")
    pdf.styled_table(
        ["Setting", "Description"],
        [
            ["Presets", "default, enterprise-blue, healthcare"],
            ["CSS variables", "Primary, secondary, accent colors"],
            ["Typography", "Font family overrides"],
            ["custom_css", "Advanced enterprise overrides"],
        ],
        [2, 5],
    )

    pdf.section_title("15.2", "Feature Modules")
    pdf.styled_table(
        ["Module ID", "Tier", "Default", "Description"],
        [
            ["cicd_agent", "starter", "on", "CI/CD agent"],
            ["monitoring_agent", "starter", "on", "Monitoring agent"],
            ["slack_app", "starter", "on", "Slack integration"],
            ["infra_agent", "pro", "off", "Infrastructure agent"],
            ["cost_agent", "pro", "off", "Cost agent"],
            ["knowledge_graph", "pro", "off", "Knowledge graph"],
            ["report_engine", "pro", "off", "Reports"],
            ["compliance_dashboard", "pro", "off", "Compliance UI"],
            ["security_agent", "enterprise", "off", "Security agent"],
            ["custom_theming", "enterprise", "off", "Branding"],
            ["sso_saml", "enterprise", "off", "SSO / SAML"],
            ["module_marketplace", "enterprise", "off", "Optional modules"],
            ["air_gapped_mode", "enterprise", "off", "Offline profile"],
            ["fine_tuning", "enterprise", "off", "Model tuning"],
        ],
        [2.5, 1.5, 1, 3],
    )
    pdf.body("Override via Helm featureGates.* in values.yaml, API PUT /api/v1/enterprise/modules/{module_id}, or super admin UI /settings/features.")

    pdf.section_title("15.3", "Data Residency Profiles")
    pdf.styled_table(
        ["Profile", "Use Case"],
        [
            ["EU", "GDPR-focused data location"],
            ["On-prem", "Customer-controlled region"],
            ["Air-gapped", "No external LLM egress; values-airgapped.yaml"],
        ],
        [2, 5],
    )

    pdf.section_title("15.4", "Retention Policies")
    pdf.body("Super admins set retention at /settings/retention. Run enforcement: POST /api/v1/compliance/retention/run")

    pdf.section_title("15.5", "Helm Customization")
    pdf.styled_table(
        ["Values File", "Purpose"],
        [
            ["values.yaml", "Baseline defaults"],
            ["values-onprem.yaml", "Self-hosted storage, MinIO hooks"],
            ["values-aws.yaml", "ALB ingress, RDS/ElastiCache external DBs"],
            ["values-airgapped.yaml", "Private registry, local LLM"],
        ],
        [3, 5],
    )

    # ═══════════════════════════════════════════════════════════
    # CHAPTER 16 — API
    # ═══════════════════════════════════════════════════════════
    pdf.chapter_title("16", "API Overview")
    pdf.body("Base URL: https://<your-host>/api/v1")
    pdf.body("Authentication: Authorization: Bearer <access_token> unless noted public.")

    pdf.section_title("16.1", "Public Endpoints")
    pdf.styled_table(
        ["Method", "Path", "Description"],
        [
            ["GET", "/health", "Liveness"],
            ["GET", "/ready", "Readiness"],
            ["GET", "/api/v1", "API metadata"],
            ["POST", "/api/v1/auth/login", "Login (password grant)"],
            ["POST", "/api/v1/auth/mfa/verify", "MFA step-up"],
            ["POST", "/api/v1/slack/events", "Slack Events API"],
            ["POST", "/api/v1/slack/commands", "Slack slash commands"],
        ],
        [1, 3, 4],
    )

    pdf.section_title("16.2", "Authenticated API Groups")
    pdf.styled_table(
        ["Group", "Prefix", "Highlights"],
        [
            ["Auth", "/auth", "me, refresh, logout"],
            ["Agents", "/agents", "CRUD, tasks, approve, promote"],
            ["Connectors", "/connectors", "types, test, execute"],
            ["Activity", "/activity", "feed + WebSocket"],
            ["Audit", "/audit", "events, verify chain"],
            ["LLM", "/llm", "interactions, summary, prompt access"],
            ["Knowledge graph", "/knowledge-graph", "graph, impact, incidents"],
            ["Reports", "/reports", "activity, confidence, compliance"],
            ["Compliance", "/compliance", "evidence, DSR, retention, residency, SoD"],
            ["Enterprise", "/enterprise", "SSO, theme, modules, fine-tuning"],
            ["Permissions", "/permissions", "me, check, ABAC"],
            ["Classification", "/classification", "classify, mask-pii"],
            ["Vault", "/vault", "health"],
        ],
        [2, 2.5, 4],
    )

    pdf.section_title("16.3", "Example: Verify Audit Chain")
    pdf.code_block('curl -s -H "Authorization: Bearer $TOKEN" \\\n  "https://aiops.example.com/api/v1/audit/verify" | jq .')

    pdf.section_title("16.4", "Example: Create Connector")
    pdf.code_block(
        'curl -s -X POST -H "Authorization: Bearer $TOKEN" \\\n'
        '  -H "Content-Type: application/json" \\\n'
        "  -d '{\"type\":\"github\",\"name\":\"prod-github\",\"config\":{\"org\":\"acme\"}}' \\\n"
        '  "https://aiops.example.com/api/v1/connectors"'
    )

    # ═══════════════════════════════════════════════════════════
    # CHAPTER 17 — EULA
    # ═══════════════════════════════════════════════════════════
    pdf.chapter_title("17", "End User License Agreement (EULA)")

    pdf.warning_box("Legal Notice",
        "The repository does not include a finalized EULA file. The text below is a "
        "DRAFT TEMPLATE for commercial deployment. Your legal counsel must review and "
        "approve before customer distribution. Replace bracketed placeholders with "
        "executed contract terms."
    )
    pdf.ln(2)
    pdf.bold_body("EFFECTIVE DATE: [DATE]")
    pdf.bold_body("LICENSOR: [COMPANY LEGAL NAME] ('Licensor')")
    pdf.bold_body("LICENSEE: [CUSTOMER LEGAL NAME] ('Licensee')")
    pdf.bold_body("PRODUCT: AIOps Orchestration Platform software, documentation, and updates ('Software')")
    pdf.ln(2)

    eula_sections = [
        ("1. Grant of License",
         "Subject to payment of applicable fees and compliance with this Agreement, Licensor grants "
         "Licensee a non-exclusive, non-transferable license to install and use the Software solely "
         "for Licensee's internal business operations during the Subscription Term."),
        ("2. Restrictions",
         "Licensee shall not: (a) copy, modify, or create derivative works except as expressly "
         "permitted; (b) reverse engineer, decompile, or disassemble except where prohibited by law; "
         "(c) sublicense, resell, host for third parties, or operate a competing service; "
         "(d) remove proprietary notices or circumvent license enforcement; "
         "(e) use in violation of applicable law or export control regulations."),
        ("3. Ownership",
         "The Software, all copies, and intellectual property rights remain the exclusive property "
         "of Licensor. No rights are granted except as expressly stated."),
        ("4. Subscription & Support",
         "Tier: [Starter / Pro / Enterprise]. Support level: [Community / Priority / Dedicated CSM "
         "per order form]. SLA: As defined in the Order Form (Enterprise only unless otherwise stated)."),
        ("5. Data & Privacy",
         "Licensee retains ownership of Customer Data processed by the Software. Licensor processes "
         "personal data per the Data Processing Agreement (DPA) when applicable. Audit logs generated "
         "by the Software are part of the platform integrity controls."),
        ("6. Confidentiality",
         "Each party protects the other's confidential information with reasonable care. The Software "
         "and pricing are Licensor confidential information."),
        ("7. Warranty Disclaimer",
         'THE SOFTWARE IS PROVIDED "AS IS" EXCEPT AS EXPRESSLY SET IN THE ORDER FORM. LICENSOR '
         "DISCLAIMS ALL IMPLIED WARRANTIES INCLUDING MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE."),
        ("8. Limitation of Liability",
         "TO THE MAXIMUM EXTENT PERMITTED BY LAW, LICENSOR'S AGGREGATE LIABILITY SHALL NOT EXCEED "
         "FEES PAID BY LICENSEE IN THE TWELVE (12) MONTHS PRECEDING THE CLAIM. NEITHER PARTY IS "
         "LIABLE FOR INDIRECT, INCIDENTAL, OR CONSEQUENTIAL DAMAGES."),
        ("9. Term & Termination",
         "This Agreement begins on the Effective Date and continues for the Subscription Term. "
         "Either party may terminate for material breach not cured within 30 days of notice. "
         "Upon termination, Licensee must cease use and destroy copies except archived audit records."),
        ("10. Governing Law",
         "This Agreement is governed by the laws of [JURISDICTION], excluding conflict-of-law rules. "
         "Courts in [VENUE] have exclusive jurisdiction."),
        ("11. Entire Agreement",
         "This EULA, the Order Form, DPA, and any Business Associate Agreement (BAA) for HIPAA "
         "customers constitute the entire agreement and supersede prior discussions."),
    ]
    for title, text in eula_sections:
        pdf.subsection_title(title)
        pdf.body(text)

    pdf.body("Contact for legal notices: [LEGAL@COMPANY.COM]")

    # ═══════════════════════════════════════════════════════════
    # CHAPTER 18 — FAQs
    # ═══════════════════════════════════════════════════════════
    pdf.chapter_title("18", "Frequently Asked Questions (FAQs)")

    faqs = [
        ("General", [
            ("Do I need to be an AI expert to use the platform?",
             "No. Operators work through dashboards, approvals, and connectors. AI is embedded in agents; you govern modes and policies."),
            ("Will the platform automatically change production without asking?",
             "Only if an agent is in Autonomous mode, policies allow it, and confidence thresholds are met. Default onboarding keeps production in Advisory or Supervised."),
            ("What is the difference between the website and the dashboard?",
             "The website is public marketing. The dashboard is where you operate agents and connectors."),
        ]),
        ("Security & Compliance", [
            ("Can audit logs be deleted?",
             "No. Database triggers block UPDATE/DELETE on audit tables. This is intentional for compliance."),
            ("Are LLM prompts stored?",
             "Only cryptographic hashes of prompts are stored by default. Admins can request audited prompt access."),
            ("Which compliance frameworks are supported?",
             "Mappings for SOC 2, ISO 27001, GDPR, and HIPAA are included. Your auditor validates your deployment."),
            ("Is air-gapped deployment supported?",
             "Yes, on Enterprise tier with values-airgapped.yaml and local LLM option."),
        ]),
        ("Connectors & Agents", [
            ("How many connectors can I use?",
             "Starter: 10. Pro and Enterprise: 31+ native types. Enterprise may add custom connectors."),
            ("Does the platform support GitLab?",
             "The current registry includes GitHub and Bitbucket. GitLab may be on the roadmap -- confirm with your account team."),
            ("How do I add a new tool?",
             "Use Connectors -> New, select the type, provide least-privilege credentials, and run Test."),
            ("What happens if a connector fails health check?",
             "Agents depending on it receive lower confidence scores and may require manual approval."),
        ]),
        ("Deployment & Operations", [
            ("Docker Compose vs Kubernetes?",
             "Compose is for evaluation and small pilots. Production should use Helm on Kubernetes 1.27+."),
            ("How do I upgrade?",
             "helm upgrade plus Alembic migrations (make migrate). Follow the upgrade guide."),
            ("What are the default dev passwords?",
             "Documented in README for local use only. Rotate immediately in any shared or production environment."),
        ]),
        ("Licensing & Billing", [
            ("Can I mix agent modes across environments?",
             "Yes. Typical pattern: Advisory everywhere week 1; Supervised in staging week 2-3; Autonomous only where approved."),
            ("Who can promote an agent to Autonomous?",
             "Admin or super_admin, after eligibility checks and security sign-off."),
        ]),
    ]

    for category, items in faqs:
        pdf.subsection_title(category)
        for q, a in items:
            if pdf.get_y() > pdf.h - 35:
                pdf.add_page()
            pdf.set_x(20)
            pdf.set_font("Helvetica", "B", 10)
            pdf.set_text_color(*BRAND_DARK)
            pdf.multi_cell(0, 5.5, f"Q: {q}")
            pdf.set_x(20)
            pdf.set_font("Helvetica", "", 10)
            pdf.multi_cell(0, 5.5, f"A: {a}")
            pdf.ln(2)

    # ═══════════════════════════════════════════════════════════
    # CHAPTER 19 — TROUBLESHOOTING
    # ═══════════════════════════════════════════════════════════
    pdf.chapter_title("19", "Troubleshooting")

    pdf.styled_table(
        ["Symptom", "Likely Cause", "What to Do"],
        [
            ["/ready fails", "Postgres or Vault down", "Check docker compose ps or kubectl get pods; verify DATABASE_URL, VAULT_ADDR"],
            ["Login works but API 403", "Role or OPA denial", "Confirm Keycloak role mapping; check OPA logs; call /api/v1/permissions/me"],
            ["Empty knowledge graph", "Neo4j not seeded", "Run scripts/seed_knowledge_graph.py or POST /api/v1/knowledge-graph/seed"],
            ["Connector test fails", "Bad credentials or TLS", "Re-enter token in Vault path; verify outbound firewall"],
            ["Slack approvals silent", "Bot not installed", "Verify SLACK_* secrets; reinstall Slack app scopes"],
            ["MFA loop", "Clock skew or wrong TOTP", "Sync NTP on client; re-enroll MFA device in Keycloak"],
            ["High LLM cost", "Autonomous agents without caps", "Review /llm; tighten confidence; stay in Supervised"],
            ["Audit verify fails", "DB tampering or restore corruption", "Stop processing; preserve volume; engage security incident process"],
        ],
        [2, 2.5, 4],
    )

    pdf.section_title("19.1", "Log Locations")
    pdf.styled_table(
        ["Environment", "API Logs"],
        [
            ["Docker Compose", "docker compose logs api-gateway"],
            ["Kubernetes", "kubectl logs deploy/aiops-platform-api-gateway -n aiops"],
        ],
        [2, 6],
    )

    # ═══════════════════════════════════════════════════════════
    # CHAPTER 20 — GLOSSARY
    # ═══════════════════════════════════════════════════════════
    pdf.chapter_title("20", "Glossary")

    glossary = [
        ("ABAC", "Attribute-Based Access Control"),
        ("Advisory mode", "Agent recommends only; humans execute"),
        ("Agent", "Specialized automation worker (CI/CD, Monitoring, etc.)"),
        ("AIOps", "AI for IT operations -- using ML/AI on operational data"),
        ("AppRole", "Vault authentication method for machines"),
        ("Autonomous mode", "Agent may execute without approval when policy allows"),
        ("Blast radius", "Set of services affected by a failure"),
        ("Connector", "Integration plugin to external tools"),
        ("DSR", "Data Subject Request (GDPR)"),
        ("Helm", "Kubernetes package manager"),
        ("JWKS", "JSON Web Key Set for JWT verification"),
        ("LangGraph", "Framework for stateful agent workflows"),
        ("LoRA", "Low-rank adaptation for efficient model fine-tuning"),
        ("MTTR", "Mean time to remediate"),
        ("OIDC", "OpenID Connect authentication"),
        ("OPA", "Open Policy Agent"),
        ("PKCE", "Proof Key for Code Exchange (OAuth security)"),
        ("RAG", "Retrieval-Augmented Generation"),
        ("SoD", "Separation of Duties"),
        ("Supervised mode", "Human approval required before execution"),
        ("Transit (Vault)", "Encryption-as-a-service for secrets"),
        ("Vault", "HashiCorp secrets management"),
    ]
    pdf.styled_table(
        ["Term", "Definition"],
        [[t, d] for t, d in glossary],
        [2, 6],
    )

    # ═══════════════════════════════════════════════════════════
    # CHAPTER 21 — DOCUMENT HISTORY
    # ═══════════════════════════════════════════════════════════
    pdf.chapter_title("21", "Document History & Support")

    pdf.section_title("21.1", "Version History")
    pdf.styled_table(
        ["Version", "Date", "Changes"],
        [
            ["1.0", "May 2026", "Initial comprehensive platform manual"],
        ],
        [1, 2, 5],
    )

    pdf.section_title("21.2", "Internal References")
    pdf.bullet("Repository README: /README.md")
    pdf.bullet("Operations runbooks: /docs/operations/")
    pdf.bullet("Compliance mappings: /docs/compliance/")
    pdf.bullet("Helm chart: /infra/helm/aiops-platform/")
    pdf.ln(3)

    pdf.section_title("21.3", "Support Channels")
    pdf.styled_table(
        ["Tier", "Channel"],
        [
            ["Starter", "Community documentation + email"],
            ["Pro", "Priority support ticket queue"],
            ["Enterprise", "Dedicated CSM + SLA-backed response"],
        ],
        [2, 6],
    )

    # ── Back cover ────────────────────────────────────────────
    pdf.add_page()
    pdf.set_fill_color(*BRAND_PURPLE)
    pdf.rect(0, 0, pdf.w, pdf.h, "F")
    pdf.set_y(100)
    pdf.set_font("Helvetica", "B", 28)
    pdf.set_text_color(*WHITE)
    pdf.cell(0, 14, "AIOps Orchestration Platform", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font("Helvetica", "", 14)
    pdf.cell(0, 8, "Purplehornbill", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10)
    pdf.set_draw_color(*WHITE)
    pdf.set_line_width(0.4)
    pdf.line(70, pdf.get_y(), pdf.w - 70, pdf.get_y())
    pdf.ln(10)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 7, "Platform Manual v1.0  |  May 2026", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 7, "Confidential  |  All rights reserved", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(30)
    pdf.set_font("Helvetica", "I", 10)
    pdf.cell(0, 7, "End of Document", align="C")

    # ── Save ──────────────────────────────────────────────────
    out_dir = os.path.dirname(os.path.abspath(__file__))
    out_path = os.path.join(os.path.dirname(out_dir), "docs", "AIOps_Platform_Manual_v1.0.pdf")
    pdf.output(out_path)
    return out_path


if __name__ == "__main__":
    path = build_pdf()
    print(f"PDF generated: {path}")
    print(f"Pages: manual generated successfully")
