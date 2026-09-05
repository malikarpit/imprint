"""IMPRINT-1 Project Doctor triage engine.

Source: DIAGNOSTICS-SPEC.md §6–§7; PREFLIGHT-SPEC.md §3–§4.
Analyzes preflight diagnostic records to perform failure ownership attribution
and generate actionable project health reports.
"""

from __future__ import annotations

from typing import Sequence
from .models import (
    DiagnosticOwner,
    DoctorReport,
    FileDiagnosticRecord,
    FileDisposition,
    PreflightReport,
)
from .reason_codes import ReasonCode


class ProjectDoctor:
    """Automated diagnostic triage and bug suspicion engine."""

    def diagnose(self, preflight: PreflightReport) -> DoctorReport:
        """Analyze preflight results and generate a holistic DoctorReport."""
        imprint_bugs = 0
        project_issues = 0
        compatibility_issues = 0
        policy_exclusions = 0

        syntax_error_files: list[str] = []
        encoding_error_files: list[str] = []
        crashed_adapters: dict[str, list[str]] = {}
        unsupported_langs: dict[str, int] = {}
        large_files: list[str] = []
        root_causes: list[str] = []
        recommendations: list[str] = []

        for record in preflight.diagnostics:
            if record.disposition == FileDisposition.POLICY_EXCLUDED:
                policy_exclusions += 1
                continue

            if record.owner == DiagnosticOwner.IMPRINT:
                imprint_bugs += 1
                lang = record.language_id or "unknown"
                crashed_adapters.setdefault(lang, []).append(record.path)

            elif record.owner == DiagnosticOwner.COMPATIBILITY:
                compatibility_issues += 1
                if record.language_id:
                    unsupported_langs[record.language_id] = (
                        unsupported_langs.get(record.language_id, 0) + 1
                    )

            elif record.owner == DiagnosticOwner.PROJECT:
                if record.disposition in (
                    FileDisposition.UNPROCESSABLE,
                    FileDisposition.AMBIGUOUS,
                ):
                    project_issues += 1
                    if record.reason_code == ReasonCode.PARSER_ERROR:
                        syntax_error_files.append(record.path)
                    elif record.reason_code == ReasonCode.ENCODING_ERROR:
                        encoding_error_files.append(record.path)
                    elif record.reason_code == ReasonCode.FILE_TOO_LARGE:
                        large_files.append(record.path)

        # -------------------------------------------------------------------
        # Root-Cause Synthesis
        # -------------------------------------------------------------------
        if crashed_adapters:
            for lang, files in crashed_adapters.items():
                root_causes.append(
                    f"IMPRINT adapter '{lang}' crashed while parsing {len(files)} file(s): "
                    + ", ".join(files[:3])
                    + ("..." if len(files) > 3 else "")
                )
                recommendations.append(
                    f"File an IMPRINT issue with logs for the '{lang}' adapter crash."
                )

        if syntax_error_files:
            root_causes.append(
                f"Source code syntax errors detected in {len(syntax_error_files)} file(s): "
                + ", ".join(syntax_error_files[:3])
                + ("..." if len(syntax_error_files) > 3 else "")
            )
            recommendations.append(
                "Resolve language syntax errors in the affected project files before signing."
            )

        if encoding_error_files:
            root_causes.append(
                f"Non-UTF-8 character encoding found in {len(encoding_error_files)} file(s): "
                + ", ".join(encoding_error_files[:3])
            )
            recommendations.append(
                "Convert source files to UTF-8 encoding or configure exclusion patterns."
            )

        if large_files:
            root_causes.append(
                f"{len(large_files)} file(s) exceed maximum size limit (50MB): "
                + ", ".join(large_files[:2])
            )
            recommendations.append(
                "Exclude large data or binary artifacts from the imprint manifest."
            )

        if unsupported_langs:
            langs_str = ", ".join(f"{k} ({v})" for k, v in unsupported_langs.items())
            root_causes.append(
                f"Project contains files in languages without Tier-1 adapters: {langs_str}."
            )
            recommendations.append(
                "These files are tracked by digest. An external adapter can be added for AST analysis."
            )

        # -------------------------------------------------------------------
        # Health Status Determination
        # -------------------------------------------------------------------
        if imprint_bugs > 0:
            health_status = "IMPRINT_BUG_SUSPECTED"
        elif project_issues > 0:
            health_status = "PROJECT_ACTION_REQUIRED"
        elif compatibility_issues > 0 and preflight.imprinted_count == 0:
            health_status = "COMPATIBILITY_GAP"
        else:
            health_status = "HEALTHY"

        if not root_causes:
            root_causes.append(
                f"Project is healthy. {preflight.imprinted_count}/{preflight.eligible_count} "
                f"eligible files ({preflight.eligible_coverage:.1%}) ready for imprinting."
            )

        if not recommendations:
            recommendations.append("Run 'imprint sign' to generate or update the project manifest.")

        return DoctorReport(
            preflight=preflight,
            imprint_bugs_suspected=imprint_bugs,
            project_issues=project_issues,
            compatibility_issues=compatibility_issues,
            policy_exclusions=policy_exclusions,
            root_cause_analysis=root_causes,
            recommendations=recommendations,
            health_status=health_status,
        )
