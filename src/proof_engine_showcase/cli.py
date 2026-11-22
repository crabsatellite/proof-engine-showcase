"""Freeze, review, and package a standalone exhibit."""

import argparse
from hashlib import sha256
from importlib.metadata import PackageNotFoundError, version
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
import tempfile
from urllib.parse import urlsplit


SCHEMA = 1
FILE_EXTENSIONS = {".html", ".css", ".js", ".svg", ".png", ".webp", ".jpg", ".jpeg", ".woff2"}
METADATA = (
    "title", "language", "statement", "scope", "reader_start", "source_version",
    "source_locator", "preparer",
)
ROLES = {
    "cold-reader": ("retelling", "application", "boundary"),
    "mathematical": ("statement_check", "reasoning_check", "source_check"),
    "browser": ("environment", "interaction_check", "keyboard_check", "layout_check"),
}


class ExhibitError(ValueError):
    """Invalid exhibit or missing evidence."""


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def as_mapping(value, label):
    if not isinstance(value, dict):
        raise ExhibitError(f"{label} must be an object")
    return value


def field(mapping, key):
    value = mapping.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ExhibitError(f"{key} must be a nonempty string")
    return value.strip()


def file_bytes(root, name):
    if not isinstance(name, str) or not re.fullmatch(r"[a-zA-Z0-9_./-]+", name):
        raise ExhibitError(f"Invalid asset path: {name!r}")
    relative = PurePosixPath(name)
    if relative.is_absolute() or relative.as_posix() != name or any(
        part.startswith(".")
        or part.endswith(".")
        or part.lower() in {"private", "secrets", "credentials", "sessions"}
        or ".private." in part.lower()
        or ".local." in part.lower()
        for part in relative.parts
    ):
        raise ExhibitError(f"Invalid asset path: {name!r}")
    if relative.suffix.lower() not in FILE_EXTENSIONS:
        raise ExhibitError(f"Unsupported asset file type: {name}")
    current = root
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            raise ExhibitError(f"Symlink in asset path: {name}")
    if not current.resolve().is_relative_to(root) or not current.is_file():
        raise ExhibitError(f"Asset must be a regular file below the exhibit: {name}")
    return current.read_bytes()


def _first_project_receipt(project: Path, session: str, key: Path | None) -> str:
    try:
        from paper_infrastructure.errors import PaperInfrastructureError
        from paper_infrastructure.io import resolve_inside
        from proof_engine_understanding.understanding import inspect_session
    except ModuleNotFoundError as exc:
        raise ExhibitError("A first-project exhibit requires Understanding and Paper Infrastructure") from exc
    project = project.resolve()
    try:
        path = resolve_inside(project, session).with_suffix(".completion.json")
        if not path.resolve().is_relative_to(project) or not path.is_file():
            raise ExhibitError("First-project exhibit requires a current Understanding completion receipt")
        before = path.read_bytes()
        report = inspect_session(project, session, verify_kernel=True, key=key)
        human_review = report.get("human_endpoint_review") or {}
        if not (
            report["complete"]
            and report["completion_receipt"] == "current"
            and human_review.get("required") is True
            and human_review.get("status") == "declared-human-review-recorded"
            and path.read_bytes() == before
        ):
            raise ExhibitError("Understanding completion or human endpoint review is missing or stale")
    except PaperInfrastructureError as exc:
        raise ExhibitError(f"Cannot verify first-project Understanding evidence: {exc}") from exc
    return sha256(before).hexdigest()


def snapshot(manifest, understanding_project=None, understanding_key=None):
    manifest = manifest.resolve()
    spec = as_mapping(read_json(manifest), "Exhibit manifest")
    if type(spec.get("schema")) is not int or spec["schema"] != SCHEMA:
        raise ExhibitError(f"Expected exhibit schema {SCHEMA}")
    unknown = spec.keys() - {*METADATA, "schema", "assets", "source_url", "first_project_session"}
    if unknown:
        raise ExhibitError("Unknown manifest fields: " + ", ".join(sorted(unknown)))
    metadata = {key: field(spec, key) for key in METADATA}
    source_url = field(spec, "source_url")
    source = urlsplit(source_url)
    external = source.scheme in {"http", "https"} and source.hostname and source.username is None
    if not external and not re.fullmatch(r"#[a-zA-Z][a-zA-Z0-9_-]*", source_url):
        raise ExhibitError("source_url must be an HTTP(S) URL without credentials or a page anchor")
    metadata["source_url"] = source_url
    if "first_project_session" in spec:
        if understanding_project is None:
            raise ExhibitError("Pass --understanding-project for a first-project exhibit")
        metadata["understanding_completion_sha256"] = _first_project_receipt(
            understanding_project, field(spec, "first_project_session"), understanding_key,
        )
    elif understanding_project is not None or understanding_key is not None:
        raise ExhibitError("Add first_project_session to the exhibit manifest to verify an Understanding handoff")
    names = spec.get("assets")
    if not isinstance(names, list) or "index.html" not in names:
        raise ExhibitError("assets must list index.html and all distributable files")
    assets = {}
    casefolded = set()
    for name in names:
        payload = file_bytes(manifest.parent, name)
        if name.casefold() in casefolded:
            raise ExhibitError(f"Duplicate asset path: {name}")
        casefolded.add(name.casefold())
        assets[name] = payload
    record = {
        "schema": SCHEMA,
        **metadata,
        "files": {name: sha256(data).hexdigest() for name, data in sorted(assets.items())},
    }
    canonical = json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    record["digest"] = sha256(canonical.encode("utf-8")).hexdigest()
    return record, assets


def check_reviews(record, path):
    reviews = read_json(path)
    if not isinstance(reviews, list):
        raise ExhibitError("Reviews must be a list of reports")
    accepted = {}
    actors = {"cold-reader": "", "mathematical": ""}
    for item in reviews:
        report = as_mapping(item, "Review")
        role = field(report, "role")
        if role not in ROLES or role in accepted:
            raise ExhibitError(f"Unknown or duplicate review role: {role}")
        if field(report, "digest") != record["digest"]:
            raise ExhibitError(f"Stale review: {role}")
        if field(report, "verdict") != "pass":
            raise ExhibitError(f"Unresolved review: {role}")
        actor = field(report, "actor").casefold()
        if role in actors:
            if actor == record["preparer"].casefold() or actor in actors.values():
                raise ExhibitError(f"Independent review requires a separate actor: {role}")
            actors[role] = actor
        if role == "cold-reader":
            reader_type = field(report, "reader_type")
            if reader_type not in {"human", "simulated"}:
                raise ExhibitError("reader_type must be human or simulated")
        evidence = as_mapping(report.get("evidence"), "Review evidence")
        for key in ROLES[role]:
            field(evidence, key)
        accepted[role] = report
    missing = ROLES.keys() - accepted.keys()
    if missing:
        raise ExhibitError("Missing completed reviews: " + ", ".join(sorted(missing)))
    return accepted["cold-reader"]["reader_type"].strip()


def build(manifest, output, reviews, draft, understanding_project=None, understanding_key=None):
    record, assets = snapshot(manifest, understanding_project, understanding_key)
    reader_type = None if draft else check_reviews(record, reviews)
    output = output.resolve()
    if output.exists():
        raise ExhibitError(f"Output already exists: {output}")
    if not output.parent.is_dir():
        raise ExhibitError(f"Output parent does not exist: {output.parent}")
    with tempfile.TemporaryDirectory(prefix=".showcase-", dir=output.parent) as temp:
        staged = Path(temp) / "site"
        staged.mkdir()
        for name, data in assets.items():
            target = staged / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        staged.rename(output)
    return {
        "output": str(output),
        "digest": record["digest"],
        "status": "draft" if draft else "review-records-checked",
        "reader_type": reader_type,
        "first_project": "understanding_completion_sha256" in record,
    }


def install_skill(skills_dir, replace):
    name = "proof-engine-showcase"
    data = (Path(__file__).with_name(name) / "SKILL.md").read_bytes()
    destination = skills_dir.expanduser().resolve() / name
    if destination.is_symlink():
        raise ExhibitError("Skill destination is a symlink")
    target = destination / "SKILL.md"
    if target.is_symlink():
        raise ExhibitError("Skill file is a symlink")
    if target.is_file():
        if target.read_bytes() == data:
            return {"installed": str(target), "status": "current"}
        if not replace:
            raise ExhibitError(f"Skill already exists; use --replace after inspecting {target}")
    destination.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".skill-", dir=destination) as temp:
        staged = Path(temp) / "SKILL.md"
        staged.write_bytes(data)
        staged.replace(target)
    return {"installed": str(target), "status": "installed"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    try:
        installed_version = version("proof-engine-showcase")
    except PackageNotFoundError:
        installed_version = "source checkout"
    parser.add_argument("--version", action="version", version=installed_version)
    commands = parser.add_subparsers(dest="command", required=True)
    freeze = commands.add_parser("freeze", help="print the manifest and content digest")
    freeze.add_argument("manifest", type=Path)
    package = commands.add_parser("build", help="copy allowlisted files to a new directory")
    package.add_argument("manifest", type=Path)
    package.add_argument("output", type=Path)
    mode = package.add_mutually_exclusive_group(required=True)
    mode.add_argument("--draft", action="store_true", help="package for local review")
    mode.add_argument("--reviews", type=Path, help="require three current review records")
    for command in (freeze, package):
        command.add_argument("--understanding-project", type=Path)
        command.add_argument("--understanding-key", type=Path)
    skill = commands.add_parser("install-skill", help="install the bundled Codex skill")
    codex_home = os.environ.get("CODEX_HOME")
    default_skills = (Path(codex_home) if codex_home else Path.home() / ".codex") / "skills"
    skill.add_argument("--skills-dir", type=Path, default=default_skills)
    skill.add_argument("--replace", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "freeze":
            result, _ = snapshot(args.manifest, args.understanding_project, args.understanding_key)
        elif args.command == "build":
            result = build(
                args.manifest, args.output, args.reviews, args.draft,
                args.understanding_project, args.understanding_key,
            )
        else:
            result = install_skill(args.skills_dir, args.replace)
    except (ValueError, OSError) as exc:
        print(f"proof-engine-showcase: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
