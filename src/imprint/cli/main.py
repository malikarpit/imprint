"""IMPRINT-1 CLI main entry point.

Source: CLI-SPEC.md §2–§3.
Command hierarchy: init, identity, project, artifact, sign, verify, scan,
fingerprint, inspect, status, key, registry, policy, version.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

from imprint.utils.logging import configure_logging
from imprint.version import IMPLEMENTATION_VERSION, PROTOCOL_VERSION, SCHEMA_VERSION

# Exit codes per CLI-SPEC.md §28.
EXIT_SUCCESS = 0
EXIT_VERIFICATION_FAILED = 1
EXIT_INVALID_INPUT = 2
EXIT_UNSUPPORTED = 3
EXIT_INCOMPLETE = 4
EXIT_INTERNAL_ERROR = 5


def _build_parser() -> argparse.ArgumentParser:
    parent = argparse.ArgumentParser(add_help=False)
    parent.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="Machine-readable JSON output")
    parent.add_argument("--quiet", action="store_true", default=argparse.SUPPRESS, help="Suppress non-essential output")
    parent.add_argument("--verbose", action="store_true", default=argparse.SUPPRESS, help="Verbose output")
    parent.add_argument("--no-color", action="store_true", default=argparse.SUPPRESS, help="Disable colour output")
    parent.add_argument("--project", type=str, default=argparse.SUPPRESS, help="Project root directory")

    parser = argparse.ArgumentParser(
        prog="imprint",
        description="IMPRINT — Personal Engineering Identity & Attribution Framework",
        parents=[parent],
    )
    parser.add_argument("--version", action="version", version=f"IMPRINT {IMPLEMENTATION_VERSION}")

    sub = parser.add_subparsers(dest="command", help="Available commands")

    # init
    p_init = sub.add_parser("init", parents=[parent], help="Initialize an IMPRINT project")
    p_init.add_argument("--name", type=str, help="Project name")
    p_init.add_argument("--profile", type=str, default="standard", help="Profile: minimal/stealth/standard/maximum")
    p_init.add_argument("--dry-run", action="store_true", help="Show what would be changed")

    # sign
    p_sign = sub.add_parser("sign", parents=[parent], help="Sign the project manifest")
    p_sign.add_argument("--release", action="store_true", help="Create release-level signature")
    p_sign.add_argument("--dry-run", action="store_true", help="Report without signing")
    p_sign.add_argument("--non-interactive", action="store_true")

    # verify
    p_verify = sub.add_parser("verify", parents=[parent], help="Verify project/artifact")
    p_verify.add_argument("target", nargs="?", default=".", help="Target to verify")

    # scan
    p_scan = sub.add_parser("scan", parents=[parent], help="Scan for IMPRINT evidence")
    p_scan.add_argument("target", nargs="?", default=".", help="Target to scan")
    p_scan.add_argument("--deep", action="store_true", help="Deep scan")

    # fingerprint
    p_fp = sub.add_parser("fingerprint", parents=[parent], help="Fingerprint operations")
    fp_sub = p_fp.add_subparsers(dest="fp_command")
    fp_sub.add_parser("create", parents=[parent], help="Create fingerprint")
    fp_sub.add_parser("inspect", parents=[parent], help="Inspect fingerprint")
    p_fp_cmp = fp_sub.add_parser("compare", parents=[parent], help="Compare fingerprints")
    p_fp_cmp.add_argument("path_a", help="First project/file")
    p_fp_cmp.add_argument("path_b", help="Second project/file")

    # inspect
    p_inspect = sub.add_parser("inspect", parents=[parent], help="Inspect IMPRINT metadata (read-only)")
    p_inspect.add_argument("target", nargs="?", default=".", help="File or directory")

    # stamp
    p_stamp = sub.add_parser("stamp", parents=[parent], help="Inject visible or structural attribution markers into project files")
    p_stamp.add_argument("target", nargs="?", default=".", help="Target file or project root directory")
    p_stamp.add_argument("--visible", action="store_true", help="Stamp README.md with M1 visible badge and attribution block")
    p_stamp.add_argument("--header", action="store_true", help="Stamp source files with M3 structural comment headers")
    p_stamp.add_argument("--identity", type=str, default=None, help="Identity ID to stamp (defaults to active identity)")
    p_stamp.add_argument("--project-id", type=str, default=None, help="Project ID to stamp (defaults to project config)")
    p_stamp.add_argument("--dry-run", action="store_true", help="Show files that would be modified without changing them")

    # preflight
    p_preflight = sub.add_parser("preflight", parents=[parent], help="Non-mutating project preflight & compatibility scan")
    p_preflight.add_argument("target", nargs="?", default=".", help="Target directory")
    p_preflight.add_argument("--strict", action="store_true", help="Exit with non-zero code if any file is unprocessable or unsupported")

    # doctor
    p_doctor = sub.add_parser("doctor", parents=[parent], help="Diagnose project health and triage issues")
    p_doctor.add_argument("target", nargs="?", default=".", help="Target directory")

    # capabilities
    p_cap = sub.add_parser("capabilities", parents=[parent], help="Display supported languages, formats, and engine features")
    p_cap.add_argument("query", nargs="?", default=None, help="Optional language ID or file extension")

    # status
    sub.add_parser("status", parents=[parent], help="Project status dashboard")

    # key
    p_key = sub.add_parser("key", parents=[parent], help="Key management")
    key_sub = p_key.add_subparsers(dest="key_command")
    key_sub.add_parser("list", parents=[parent], help="List keys")
    key_sub.add_parser("generate", parents=[parent], help="Generate a new key")
    key_sub.add_parser("show", parents=[parent], help="Show key info")

    # identity
    p_id = sub.add_parser("identity", parents=[parent], help="Identity operations")
    id_sub = p_id.add_subparsers(dest="id_command")
    id_sub.add_parser("show", parents=[parent], help="Show identity")
    id_sub.add_parser("status", parents=[parent], help="Identity status")

    # project
    p_proj = sub.add_parser("project", parents=[parent], help="Project operations")
    proj_sub = p_proj.add_subparsers(dest="proj_command")
    proj_sub.add_parser("show", parents=[parent], help="Show project info")
    proj_sub.add_parser("status", parents=[parent], help="Project status")

    # version (detailed)
    sub.add_parser("version-info", parents=[parent], help="Show detailed version info")

    return parser


def main(argv: Optional[list[str]] = None) -> int:
    """CLI entry point."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    parser = _build_parser()
    args = parser.parse_args(argv)
    args.project = getattr(args, "project", ".")
    args.json = getattr(args, "json", False)
    args.quiet = getattr(args, "quiet", False)
    args.verbose = getattr(args, "verbose", False)
    args.no_color = getattr(args, "no_color", False)

    configure_logging(verbose=args.verbose, quiet=args.quiet)

    if not args.command:
        parser.print_help()
        return EXIT_SUCCESS

    try:
        if args.command == "init":
            return _cmd_init(args)
        elif args.command == "sign":
            return _cmd_sign(args)
        elif args.command == "verify":
            return _cmd_verify(args)
        elif args.command == "scan":
            return _cmd_scan(args)
        elif args.command == "fingerprint":
            return _cmd_fingerprint(args)
        elif args.command == "inspect":
            return _cmd_inspect(args)
        elif args.command == "stamp":
            return _cmd_stamp(args)
        elif args.command == "preflight":
            return _cmd_preflight(args)
        elif args.command == "doctor":
            return _cmd_doctor(args)
        elif args.command == "capabilities":
            return _cmd_capabilities(args)
        elif args.command == "status":
            return _cmd_status(args)
        elif args.command == "key":
            return _cmd_key(args)
        elif args.command == "identity":
            return _cmd_identity(args)
        elif args.command == "version-info":
            return _cmd_version_info(args)
        else:
            parser.print_help()
            return EXIT_INVALID_INPUT
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        return EXIT_INTERNAL_ERROR
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return EXIT_INTERNAL_ERROR


# ---------------------------------------------------------------------------
# Command implementations.
# ---------------------------------------------------------------------------

def _build_manifest_and_evidence(
    project_root: Path,
    project_id: str,
    project_name: str,
    profile: str,
) -> dict[str, Any]:
    from imprint.core.file_id import generate_id
    from imprint.crypto.hashing import hash_file
    from imprint.fingerprint.engine import extract_project_fingerprint
    from imprint.markers import extract_markers
    from imprint.utils.time import utc_now
    from imprint.verify.scanner import scan_project

    imprint_dir = project_root / ".imprint"
    imprint_dir.mkdir(exist_ok=True)
    evidence_dir = imprint_dir / "evidence"
    evidence_dir.mkdir(exist_ok=True)

    now = utc_now()
    manifest_id = generate_id("MF")

    old_manifest_id = None
    existing_manifest_path = imprint_dir / "manifest.json"
    if existing_manifest_path.exists():
        try:
            old_manifest_id = json.loads(existing_manifest_path.read_text("utf-8")).get("manifest_id")
        except Exception:
            pass

    git_meta = {}
    try:
        from imprint.integrations.git import GitIntegration
        git = GitIntegration(project_root)
        if git.is_repo():
            gstate = git.get_state()
            git_meta = {
                "commit": gstate.commit,
                "branch": gstate.branch,
                "is_dirty": gstate.is_dirty,
            }
    except Exception:
        pass

    # Scan project files.
    files = scan_project(project_root)
    artifacts = []
    for rel_path in files:
        file_path = project_root / rel_path
        rel_posix = rel_path.as_posix()
        if rel_posix.startswith(".imprint"):
            continue
        digest = hash_file(file_path)
        artifact_id = generate_id("F")
        version_id = generate_id("V")
        artifacts.append({
            "artifact_id": artifact_id,
            "version_id": version_id,
            "path": rel_posix,
            "artifact_type": "source",
            "media_type": None,
            "size": file_path.stat().st_size,
            "digest": {
                "algorithm": "sha256",
                "value": digest,
                "scope": "raw_bytes",
            },
            "language": None,
            "fingerprint_ref": None,
            "marker_ref": None,
        })

    # Build manifest.
    manifest = {
        "object_type": "imprint_manifest",
        "manifest_id": manifest_id,
        "protocol": "IMPRINT-1",
        "schema_version": "1",
        "manifest_type": "project",
        "project_id": project_id,
        "created_at": now.isoformat(),
        "subject_id": None,
        "policy_id": None,
        "inclusion_policy": "profile_default",
        "generator": f"imprint-cli/{IMPLEMENTATION_VERSION}",
        "artifacts": sorted(artifacts, key=lambda a: a["path"]),
        "fingerprint_refs": ["evidence/fingerprint.json"],
        "marker_refs": ["evidence/markers.json"],
        "lineage_refs": ["evidence/lineage.json"],
        "provenance_refs": ["evidence/provenance.json"],
        "metadata": {
            "project_name": project_name,
            "profile": profile,
            **({"git": git_meta} if git_meta else {}),
        },
    }

    # Write manifest.
    manifest_path = imprint_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")

    # Persist evidence snapshots referenced by the manifest.
    project_fingerprint = extract_project_fingerprint(project_root)
    (evidence_dir / "fingerprint.json").write_text(
        json.dumps(project_fingerprint.to_dict(), indent=2, sort_keys=True), encoding="utf-8"
    )

    marker_records = []
    for rel_path in files:
        rel_posix = rel_path.as_posix()
        if rel_posix.startswith(".imprint"):
            continue
        try:
            content = (project_root / rel_path).read_text("utf-8", errors="replace")
            for marker in extract_markers(content, rel_posix):
                marker_records.append({
                    "marker_id": marker.marker_id,
                    "level": marker.level.value,
                    "content": marker.content,
                    "file_path": marker.file_path,
                    "line_start": marker.line_start,
                    "line_end": marker.line_end,
                    "identity_ref": marker.identity_ref,
                    "project_ref": marker.project_ref,
                })
        except (OSError, UnicodeError):
            continue
    (evidence_dir / "markers.json").write_text(json.dumps({
        "object_type": "imprint_marker_evidence",
        "schema_version": "1",
        "project_id": project_id,
        "markers": marker_records,
    }, indent=2, sort_keys=True), encoding="utf-8")
    (evidence_dir / "provenance.json").write_text(json.dumps({
        "object_type": "imprint_provenance_assertion",
        "schema_version": "1",
        "project_id": project_id,
        "manifest_id": manifest_id,
        "created_at": now.isoformat(),
    }, indent=2, sort_keys=True), encoding="utf-8")

    lineage_path = evidence_dir / "lineage.json"
    existing_edges = []
    if lineage_path.exists():
        try:
            old_lineage = json.loads(lineage_path.read_text("utf-8"))
            existing_edges = old_lineage.get("edges", [])
        except Exception:
            pass

    sig_path = imprint_dir / "signature.json"
    if sig_path.exists() and old_manifest_id and old_manifest_id != manifest_id:
        # Avoid duplicate edges
        if not any(e.get("source_id") == old_manifest_id and e.get("target_id") == manifest_id for e in existing_edges):
            existing_edges.append({
                "source_id": old_manifest_id,
                "target_id": manifest_id,
                "relation": "derived_from",
                "note": f"Evolved to manifest {manifest_id}",
            })

    lineage_path.write_text(json.dumps({
        "object_type": "imprint_lineage_graph",
        "schema_version": "1",
        "project_id": project_id,
        "edges": existing_edges,
    }, indent=2, sort_keys=True), encoding="utf-8")

    return manifest


def _cmd_init(args: argparse.Namespace) -> int:
    """Initialize an IMPRINT project — CLI-SPEC.md §8."""
    from imprint.core.file_id import generate_id
    from imprint.utils.time import utc_now

    project_root = Path(args.project).resolve()
    project_name = args.name or project_root.name

    if args.dry_run:
        print(f"Would initialize IMPRINT project '{project_name}' at {project_root}")
        print(f"  Profile: {args.profile}")
        print(f"  Would create: .imprint/")
        return EXIT_SUCCESS

    # Create .imprint directory.
    imprint_dir = project_root / ".imprint"
    imprint_dir.mkdir(exist_ok=True)
    config_path = imprint_dir / "config.json"

    # Reuse project_id if already configured, or generate new
    if config_path.exists():
        try:
            existing_config = json.loads(config_path.read_text("utf-8"))
            project_id = existing_config.get("project_id", generate_id("P"))
        except Exception:
            project_id = generate_id("P")
    else:
        project_id = generate_id("P")

    manifest = _build_manifest_and_evidence(
        project_root, project_id, project_name, args.profile
    )

    now = utc_now()
    # Write project config.
    config = {
        "project_id": project_id,
        "project_name": project_name,
        "protocol": "IMPRINT-1",
        "profile": args.profile,
        "created_at": now.isoformat(),
    }
    config_path.write_text(json.dumps(config, indent=2), encoding="utf-8")

    if not args.quiet:
        print(f"Initialized IMPRINT project: {project_name}")
        print(f"  Project ID:  {project_id}")
        print(f"  Manifest ID: {manifest['manifest_id']}")
        print(f"  Profile:     {args.profile}")
        print(f"  Artifacts:   {len(manifest['artifacts'])}")
        print(f"  Location:    {imprint_dir}")

    if args.json:
        print(json.dumps(config, indent=2))

    return EXIT_SUCCESS


def _cmd_sign(args: argparse.Namespace) -> int:
    """Sign the project manifest — CLI-SPEC.md §9."""
    from imprint.crypto.signing import generate_signing_keypair, sign_object, public_key_bytes
    from imprint.core.file_id import generate_id
    import getpass

    project_root = Path(args.project).resolve()
    imprint_dir = project_root / ".imprint"
    manifest_path = imprint_dir / "manifest.json"

    if not manifest_path.exists():
        print("Error: No manifest.json found. Run 'imprint init' first.", file=sys.stderr)
        return EXIT_INVALID_INPUT

    manifest_data = json.loads(manifest_path.read_text("utf-8"))
    project_id = manifest_data.get("project_id", "unknown")
    project_name = manifest_data.get("metadata", {}).get("project_name", project_root.name)
    profile = manifest_data.get("metadata", {}).get("profile", "standard")

    if args.dry_run:
        print("Would sign manifest:")
        print(f"  Project:  {project_id}")
        print(f"  Manifest: {manifest_data.get('manifest_id')}")
        return EXIT_SUCCESS

    # Refresh manifest and evidence snapshot to represent current working tree
    manifest_data = _build_manifest_and_evidence(
        project_root, project_id, project_name, profile
    )

    # Generate or load key.
    private_key, pub_key = generate_signing_keypair()
    key_id = generate_id("K")
    identity_id = generate_id("M1")

    # Show signing context (CLI-SPEC.md §32).
    if not args.non_interactive and not args.quiet:
        print("Signing context:")
        print(f"  Identity:  {identity_id}")
        print(f"  Key:       {key_id}")
        print(f"  Project:   {project_id}")
        print(f"  Manifest:  {manifest_data.get('manifest_id')}")

    # Sign.
    sig = sign_object(
        private_key,
        manifest_data,
        signer_identity_id=identity_id,
        signer_key_id=key_id,
        object_type="manifest",
        object_id=manifest_data.get("manifest_id", ""),
    )

    # Write signature.
    sig_path = imprint_dir / "signature.json"
    sig_path.write_text(json.dumps(sig.to_dict(), indent=2), encoding="utf-8")

    # Write public key.
    pub_path = imprint_dir / "public_key.json"
    pub_data = {
        "key_id": key_id,
        "identity_id": identity_id,
        "algorithm": "ed25519",
        "public_key_hex": public_key_bytes(pub_key).hex(),
    }
    pub_path.write_text(json.dumps(pub_data, indent=2), encoding="utf-8")

    if not args.quiet:
        print(f"\nSigned: {sig.signature_id}")

    if args.json:
        print(json.dumps(sig.to_dict(), indent=2))

    return EXIT_SUCCESS


def _cmd_verify(args: argparse.Namespace) -> int:
    """Verify project — CLI-SPEC.md §11."""
    from imprint.verify import verify_project
    from imprint.crypto.signing import load_public_key

    raw_target = args.target if args.target and args.target != "." else (args.project or ".")
    target = Path(raw_target).resolve()

    # Try to load public key from .imprint/.
    def resolve_key(identity_id: str, key_id: str):
        pub_path = target / ".imprint" / "public_key.json"
        if pub_path.exists():
            data = json.loads(pub_path.read_text("utf-8"))
            if data.get("key_id") == key_id:
                return load_public_key(bytes.fromhex(data["public_key_hex"]))
        return None

    result = verify_project(target, resolve_public_key=resolve_key)

    if args.json:
        print(json.dumps(result.to_dict(), indent=2))
    else:
        print(result.to_human_report())

    if result.overall_state.value in ("fully_verified", "cryptographically_verified"):
        return EXIT_SUCCESS
    elif result.overall_state.value in ("modified", "invalid"):
        return EXIT_VERIFICATION_FAILED
    else:
        return EXIT_INCOMPLETE


def _cmd_scan(args: argparse.Namespace) -> int:
    """Scan for evidence — CLI-SPEC.md §12."""
    from imprint.verify.scanner import scan_project, discover_imprint_dir
    from imprint.markers import extract_markers
    from imprint.languages import get_registry

    raw_target = args.target if args.target and args.target != "." else (args.project or ".")
    target = Path(raw_target).resolve()
    files = scan_project(target)
    registry = get_registry()

    has_imprint = discover_imprint_dir(target) is not None
    supported_files = 0
    marker_count = 0

    for rel in files:
        fp = target / rel
        adapter = registry.get_by_file(rel.as_posix())
        if adapter:
            supported_files += 1
        try:
            content = fp.read_text("utf-8", errors="replace")
            markers = extract_markers(content, rel.as_posix())
            marker_count += len(markers)
        except Exception:
            pass

    result = {
        "project_root": str(target),
        "total_files": len(files),
        "supported_languages": supported_files,
        "markers_found": marker_count,
        "imprint_dir": has_imprint,
    }

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Scan: {target.name}")
        print(f"  Files:              {len(files)}")
        print(f"  Language-supported: {supported_files}")
        print(f"  Markers found:      {marker_count}")
        print(f"  .imprint/ present:  {has_imprint}")

    return EXIT_SUCCESS


def _cmd_fingerprint(args: argparse.Namespace) -> int:
    """Fingerprint operations — CLI-SPEC.md §13–§14."""
    from imprint.fingerprint import extract_file_fingerprint, compare_fingerprints

    if args.fp_command == "create":
        project_root = Path(args.project).resolve()
        from imprint.verify.scanner import scan_project
        files = scan_project(project_root)
        fps = []
        for rel in files[:50]:  # Limit for performance.
            fp_path = project_root / rel
            try:
                content = fp_path.read_text("utf-8", errors="replace")
                fp = extract_file_fingerprint(content, rel.as_posix())
                fps.append(fp)
            except Exception:
                pass
        if fps:
            from imprint.fingerprint import extract_project_fingerprint
            proj_fp = extract_project_fingerprint(fps)
            if args.json:
                print(json.dumps(proj_fp.to_dict(), indent=2))
            else:
                print(f"Fingerprint: {proj_fp.fingerprint_id}")
                print(f"  Features: {len(proj_fp.features)}")
                print(f"  Coverage: {proj_fp.quality.coverage if proj_fp.quality else 0}")
        return EXIT_SUCCESS

    elif args.fp_command == "compare":
        path_a = Path(args.path_a).resolve()
        path_b = Path(args.path_b).resolve()
        try:
            content_a = path_a.read_text("utf-8", errors="replace")
            content_b = path_b.read_text("utf-8", errors="replace")
            fp_a = extract_file_fingerprint(content_a, str(path_a))
            fp_b = extract_file_fingerprint(content_b, str(path_b))
            result = compare_fingerprints(fp_a, fp_b)
            if args.json:
                print(json.dumps({
                    "similarity": result.overall_similarity,
                    "per_family": result.per_family,
                    "coverage": result.coverage,
                    "strength": result.strength,
                    "confidence": result.confidence,
                }, indent=2))
            else:
                print(f"Similarity: {result.overall_similarity:.4f}")
                for fam, score in result.per_family.items():
                    print(f"  {fam}: {score:.4f}")
                print(f"Strength: {result.strength}")
                print(f"Confidence: {result.confidence}")
        except Exception as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return EXIT_INTERNAL_ERROR
        return EXIT_SUCCESS

    return EXIT_SUCCESS


def _cmd_inspect(args: argparse.Namespace) -> int:
    """Read-only inspection — CLI-SPEC.md §15."""
    target = Path(args.target).resolve()

    # If inspecting a single non-JSON file (e.g. source code, binary, document)
    if target.is_file() and target.suffix != ".json":
        from imprint.diagnostics.classifier import FileClassifier
        from imprint.markers import extract_markers
        from imprint.fingerprint import extract_file_fingerprint

        # Determine project root by looking upwards for .imprint or stopping at parent
        root = target.parent
        cur = target.parent
        while cur != cur.parent:
            if (cur / ".imprint").is_dir():
                root = cur
                break
            cur = cur.parent

        classifier = FileClassifier(root)
        record = classifier.classify(target)

        markers_found = []
        try:
            content = target.read_text("utf-8", errors="replace")
            markers_found = extract_markers(content, str(target))
        except Exception:
            pass

        fp_info = None
        try:
            content = target.read_text("utf-8", errors="replace")
            fp = extract_file_fingerprint(content, str(target))
            fp_info = {"feature_count": len(fp.features), "sample_size": fp.sample_count}
        except Exception:
            pass

        if args.json:
            out = record.to_dict()
            out["markers"] = [
                {
                    "marker_id": m.marker_id,
                    "level": m.level.value,
                    "line_start": m.line_start,
                    "line_end": m.line_end,
                }
                for m in markers_found
            ]
            out["fingerprint"] = fp_info
            print(json.dumps(out, indent=2))
        else:
            print(f"FILE INSPECTION: {record.path}")
            print("═" * 48)
            print(f"  Disposition:      {record.disposition.value}")
            print(f"  Owner:            {record.owner.value}")
            print(f"  Capability Tier:  Level {int(record.capability_level)} ({record.capability_level.name})")
            print(f"  Language:         {record.language_id or 'none'}")
            print(f"  Adapter:          {record.adapter_id or 'none'}")
            print(f"  File Size:        {record.size_bytes} bytes")
            if record.reason_code:
                print(f"  Reason Code:      {record.reason_code.value}")
            if record.message:
                print(f"  Message:          {record.message}")
            print(f"  Markers Found:    {len(markers_found)}")
            for m in markers_found[:5]:
                print(f"    - [{m.level.value}] line {m.line_start}: {m.marker_id}")
            if fp_info:
                print(f"  Fingerprint:      {fp_info['feature_count']} features extracted")
        return EXIT_SUCCESS

    files_to_inspect: list[Path] = []

    if target.is_file() and target.suffix == ".json":
        files_to_inspect = [target]
    else:
        imprint_dir = None
        if target.is_dir():
            if target.name == ".imprint":
                imprint_dir = target
            elif (target / ".imprint").is_dir():
                imprint_dir = target / ".imprint"
        elif target.parent.name == ".imprint":
            imprint_dir = target.parent
        elif (target.parent / ".imprint").is_dir():
            imprint_dir = target.parent / ".imprint"

        if imprint_dir and imprint_dir.exists():
            files_to_inspect = [f for f in sorted(imprint_dir.iterdir()) if f.is_file() and f.suffix == ".json"]

    if not files_to_inspect:
        print("No IMPRINT metadata found.")
        return EXIT_INCOMPLETE

    for f in files_to_inspect:
        print(f"\n--- {f.name} ---")
        try:
            data = json.loads(f.read_text("utf-8"))
            if args.json:
                print(json.dumps(data, indent=2))
            else:
                for k, v in data.items():
                    if isinstance(v, (list, dict)):
                        print(f"  {k}: [{len(v)} items]" if isinstance(v, list) else f"  {k}: {{...}}")
                    else:
                        print(f"  {k}: {v}")
        except Exception:
            print("  (cannot parse)")
    return EXIT_SUCCESS


def _cmd_stamp(args: argparse.Namespace) -> int:
    """Inject visible and/or structural attribution markers into project files."""
    from imprint.markers.engine import inject_header_marker
    from imprint.markers.visible import inject_readme_attribution

    raw_target = args.target if args.target and args.target != "." else (args.project or ".")
    target_path = Path(raw_target).resolve()

    # Locate project root (look for .imprint upward if target is a file)
    if target_path.is_file():
        project_root = target_path.parent
        curr = target_path.parent
        while curr != curr.parent:
            if (curr / ".imprint").exists():
                project_root = curr
                break
            curr = curr.parent
    else:
        project_root = target_path

    # Determine project_id
    project_id = args.project_id
    if not project_id:
        cfg_file = project_root / ".imprint" / "config.json"
        if cfg_file.exists():
            try:
                cfg = json.loads(cfg_file.read_text("utf-8"))
                project_id = cfg.get("project_id")
            except Exception:
                pass
    if not project_id:
        project_id = f"IMPRINT-P-{project_root.name}"

    # Determine identity_id
    identity_id = args.identity
    if not identity_id:
        sig_file = project_root / ".imprint" / "signature.json"
        if sig_file.exists():
            try:
                sig = json.loads(sig_file.read_text("utf-8"))
                identity_id = sig.get("signer", {}).get("identity_id")
            except Exception:
                pass
    if not identity_id:
        identity_id = f"IMPRINT-M1-{project_root.name}-author"

    stamped_files: list[str] = []

    # Case 1: Target is a single file
    if target_path.is_file():
        rel = target_path.relative_to(project_root) if target_path.is_relative_to(project_root) else target_path
        content = target_path.read_text("utf-8", errors="replace")
        suffix = target_path.suffix.lower()

        if suffix in (".md", ".markdown", ".rst") or target_path.name.lower().startswith("readme"):
            new_content = inject_readme_attribution(content, identity_id, project_id)
        else:
            comment_prefix = "#"
            if suffix in (".ts", ".tsx", ".js", ".jsx", ".c", ".h", ".cpp", ".hpp"):
                comment_prefix = "//"
            elif suffix == ".sql":
                comment_prefix = "--"
            new_content = inject_header_marker(content, identity_id, project_id, comment_prefix=comment_prefix)

        if new_content != content:
            if not args.dry_run:
                target_path.write_text(new_content, encoding="utf-8")
            stamped_files.append(rel.as_posix())
            print(f"Stamped: {rel} ({'dry-run' if args.dry_run else 'modified'})")
        else:
            print(f"Already stamped: {rel}")
        return EXIT_SUCCESS

    # Case 2: Target is project root or directory
    do_visible = args.visible or (not args.visible and not args.header)
    do_header = args.header or (not args.visible and not args.header)

    # Visible stamping in README
    if do_visible:
        for r_name in ("README.md", "readme.md", "README.markdown", "README"):
            r_file = project_root / r_name
            if r_file.exists():
                content = r_file.read_text("utf-8", errors="replace")
                new_content = inject_readme_attribution(content, identity_id, project_id)
                if new_content != content:
                    if not args.dry_run:
                        r_file.write_text(new_content, encoding="utf-8")
                    stamped_files.append(r_name)
                    print(f"Stamped visible marker: {r_name}")
                else:
                    print(f"Visible marker already present: {r_name}")
                break

    # Header stamping in source files
    if do_header:
        from imprint.verify.scanner import scan_project
        for rel_str in scan_project(project_root):
            if str(rel_str).startswith(".imprint"):
                continue
            f_path = project_root / rel_str
            suffix = f_path.suffix.lower()
            if suffix not in (".py", ".ts", ".tsx", ".js", ".jsx", ".c", ".h", ".cpp", ".sql"):
                continue
            try:
                content = f_path.read_text("utf-8", errors="replace")
                comment_prefix = "#"
                if suffix in (".ts", ".tsx", ".js", ".jsx", ".c", ".h", ".cpp"):
                    comment_prefix = "//"
                elif suffix == ".sql":
                    comment_prefix = "--"
                new_content = inject_header_marker(content, identity_id, project_id, comment_prefix=comment_prefix)
                if new_content != content:
                    if not args.dry_run:
                        f_path.write_text(new_content, encoding="utf-8")
                    stamped_files.append(rel_str)
                    if len(stamped_files) <= 10:
                        print(f"Stamped header marker: {rel_str}")
            except Exception:
                continue
        if len(stamped_files) > 10:
            print(f"... and {len(stamped_files) - 10} additional source files stamped.")

    print(f"\nDone. Stamped {len(stamped_files)} file(s) with identity '{identity_id}' and project '{project_id}'.")
    return EXIT_SUCCESS


def _cmd_preflight(args: argparse.Namespace) -> int:
    """Non-mutating project preflight & compatibility scan — PREFLIGHT-SPEC.md §3."""
    from imprint.preflight import PreflightAnalyzer

    raw_target = args.target if args.target and args.target != "." else (args.project or ".")
    target = Path(raw_target).resolve()
    analyzer = PreflightAnalyzer(target)
    report = analyzer.analyze()

    if args.json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(report.to_human_report())

    if getattr(args, "strict", False) and report.compatibility_status != "fully_compatible":
        return EXIT_INCOMPLETE
    return EXIT_SUCCESS


def _cmd_doctor(args: argparse.Namespace) -> int:
    """Diagnose project health and triage issues — DIAGNOSTICS-SPEC.md §6."""
    from imprint.diagnostics import ProjectDoctor
    from imprint.preflight import PreflightAnalyzer

    raw_target = args.target if args.target and args.target != "." else (args.project or ".")
    target = Path(raw_target).resolve()
    analyzer = PreflightAnalyzer(target)
    preflight_rep = analyzer.analyze()
    doctor = ProjectDoctor()
    doc_rep = doctor.diagnose(preflight_rep)

    if args.json:
        print(json.dumps(doc_rep.to_dict(), indent=2))
    else:
        print(doc_rep.to_human_report())

    if doc_rep.health_status == "HEALTHY":
        return EXIT_SUCCESS
    elif doc_rep.health_status == "COMPATIBILITY_GAP":
        return EXIT_UNSUPPORTED
    else:
        return EXIT_VERIFICATION_FAILED


def _cmd_capabilities(args: argparse.Namespace) -> int:
    """Display supported languages, formats, and engine features — CAPABILITIES-SPEC.md §3."""
    from imprint.capabilities import (
        format_capabilities_table,
        get_all_capabilities,
        get_language_support,
    )

    if args.query:
        support = get_language_support(args.query)
        if support:
            if args.json:
                print(json.dumps(support.to_dict(), indent=2))
            else:
                print(f"Language: {support.display_name} ({support.language_id})")
                print(f"  Tier:             {support.tier}")
                print(f"  Extensions:       {', '.join(support.file_extensions)}")
                print(f"  Comment style:    {support.comment_style}")
                print(f"  AST support:      {'Yes' if support.ast_supported else 'No'}")
                print(f"  Markers support:  {'Yes' if support.markers_supported else 'No'}")
                print(f"  Fingerprint:      {'Yes' if support.fingerprint_supported else 'No'}")
                print(f"  Notes:            {support.notes}")
            return EXIT_SUCCESS
        else:
            if args.json:
                print(json.dumps({"error": f"No language support found for '{args.query}'"}, indent=2))
            else:
                print(f"No language support found for query '{args.query}'.")
            return EXIT_UNSUPPORTED

    if args.json:
        print(json.dumps(get_all_capabilities(), indent=2))
    else:
        print(format_capabilities_table())
    return EXIT_SUCCESS


def _cmd_status(args: argparse.Namespace) -> int:
    """Project dashboard — CLI-SPEC.md §16."""
    project_root = Path(args.project).resolve()
    imprint_dir = project_root / ".imprint"

    if not imprint_dir.exists():
        print("No IMPRINT project found. Run 'imprint init'.")
        return EXIT_INCOMPLETE

    config_path = imprint_dir / "config.json"
    if config_path.exists():
        config = json.loads(config_path.read_text("utf-8"))
        print(f"Project: {config.get('project_name', 'unknown')}")
        print(f"ID:      {config.get('project_id', 'unknown')}")
        print(f"Profile: {config.get('profile', 'unknown')}")

    manifest_path = imprint_dir / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text("utf-8"))
        artifacts = manifest.get("artifacts", [])
        print(f"\nManifest: present ({manifest.get('manifest_id', '')})")
        print(f"Artifacts: {len(artifacts)}")
    else:
        print("\nManifest: absent")

    sig_path = imprint_dir / "signature.json"
    print(f"Signature: {'present' if sig_path.exists() else 'absent'}")

    return EXIT_SUCCESS


def _cmd_key(args: argparse.Namespace) -> int:
    """Key operations — CLI-SPEC.md §17."""
    if args.key_command == "generate":
        from imprint.crypto.signing import generate_signing_keypair, public_key_bytes
        from imprint.crypto.fingerprints import short_fingerprint
        from imprint.core.file_id import generate_id

        priv, pub = generate_signing_keypair()
        key_id = generate_id("K")
        pub_bytes = public_key_bytes(pub)
        fp = short_fingerprint(pub_bytes)

        print(f"Generated key: {key_id}")
        print(f"  Algorithm:   ed25519")
        print(f"  Fingerprint: {fp}")
        print(f"  Public key:  {pub_bytes.hex()}")
        # Private key NOT shown (CLI-SPEC.md §17).
        return EXIT_SUCCESS

    elif args.key_command == "list":
        print("Keys: (use init + sign to create project keys)")
        return EXIT_SUCCESS

    return EXIT_SUCCESS


def _cmd_identity(args: argparse.Namespace) -> int:
    """Identity operations — CLI-SPEC.md §5."""
    print("Identity operations — use 'imprint init' to create a project identity.")
    return EXIT_SUCCESS


def _cmd_version_info(args: argparse.Namespace) -> int:
    """Detailed version info — CLI-SPEC.md §23."""
    info = {
        "protocol": PROTOCOL_VERSION,
        "implementation": IMPLEMENTATION_VERSION,
        "schema": SCHEMA_VERSION,
    }
    if args.json:
        print(json.dumps(info, indent=2))
    else:
        for k, v in info.items():
            print(f"  {k}: {v}")
    return EXIT_SUCCESS


if __name__ == "__main__":
    sys.exit(main())
