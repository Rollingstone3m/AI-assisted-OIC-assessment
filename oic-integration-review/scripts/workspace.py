#!/usr/bin/env python3
import argparse
import pathlib
import re


def safe_id(value):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,119}', value) or value.endswith('.') or value.upper().split('.')[0] in {'CON','PRN','AUX','NUL',*(f'COM{i}' for i in range(1,10)),*(f'LPT{i}' for i in range(1,10))}:
        raise ValueError('Use a safe inventory ID, integration code or solution ID')
    return value


def directory(path):
    if path.is_symlink():
        raise ValueError('Symlink rejected')
    # Reject case-only aliases on both case-sensitive and insensitive filesystems.
    for sibling in path.parent.iterdir():
        if sibling.name.casefold() == path.name.casefold() and sibling.name != path.name:
            raise ValueError('Case-insensitive name collision; use existing spelling')
    path.mkdir(mode=0o700, exist_ok=True)
    return path


def existing_file(path):
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError('Unsafe manifest path')
    return path.exists()


def write_new(path, text):
    if not existing_file(path):
        with path.open('x', encoding='utf-8') as f:
            f.write(text)


def create(root, ident, solution=None):
    root = pathlib.Path(root).resolve(strict=True)
    ident = safe_id(ident)
    if solution is not None:
        solution = safe_id(solution)
        if solution.casefold() == ident.casefold():
            raise ValueError('Solution and integration identifiers must differ')
    base = directory(root / 'integration-reviews')
    shared = directory(base / '_shared')
    directory(shared / '01-design')
    # A review has one canonical owner. Reference existing reviews instead of duplicating evidence.
    for sibling in base.iterdir():
        if sibling.name.startswith('_') or sibling.is_symlink() or not sibling.is_dir():
            continue
        if existing_file(sibling / 'solution-manifest.md'):
            if solution is not None and sibling.name == solution:
                continue
            for member in sibling.iterdir():
                if member.name.casefold() == ident.casefold():
                    if member.is_symlink():
                        raise ValueError('Symlink rejected')
                    if existing_file(member / 'integration-manifest.md'):
                        raise ValueError('Integration review already exists in another solution; reference it or explicitly plan migration')
    parent = base
    if solution is not None:
        parent = directory(base / solution)
        if existing_file(parent / 'integration-manifest.md'):
            raise ValueError('Solution name collides with a standalone integration')
        sm = parent / 'solution-manifest.md'
        existing_file(sm)
        shared = directory(parent / '_shared')
        for name in ('01-design', '02-source-code', '04-testing'):
            directory(shared / name)
        directory(parent / '_solution-reports')
        write_new(sm, f'# Solution manifest: {solution}\n\n- Business process / owners / criticality: TBD\n- Shared design, contracts, DB objects and tests: TBD\n- Dependencies and execution sequence: TBD\n- Referenced external integrations: TBD\n- Assessment history: TBD\n\n## Local integration members\n')
    # Do not silently create a second local review for an existing standalone integration.
    if solution is not None:
        for sibling in base.iterdir():
            if sibling.name.casefold() == ident.casefold():
                if sibling.is_symlink():
                    raise ValueError('Symlink rejected')
                if existing_file(sibling / 'integration-manifest.md'):
                    raise ValueError('Standalone review already exists; reference it or explicitly plan migration')
    dest = directory(parent / ident)
    if existing_file(dest / 'solution-manifest.md'):
        raise ValueError('Integration name collides with a solution')
    for name in ('01-design','02-source-code','03-runtime-evidence','04-testing','05-analysis','06-reports','07-proposed-fixes'):
        directory(dest / name)
    manifest = dest / 'integration-manifest.md'
    solution_line = f'- Solution: {solution}\n' if solution is not None else ''
    write_new(manifest, f'# Integration manifest: {ident}\n\n{solution_line}- OIC code / project: TBD\n- Environment / deployed version: TBD\n- Business process / owner / criticality: TBD\n- Source / target / pattern: TBD\n- Artifact inventory and hashes: TBD\n- Dependencies: TBD\n- Missing evidence: TBD\n- Assessment history: TBD\n')
    if solution is not None:
        # Preserve manually maintained manifest content. Append only a missing member.
        member = f'- [{ident}](./{ident}/integration-manifest.md)'
        current = sm.read_text(encoding='utf-8')
        if member not in current.splitlines():
            with sm.open('a', encoding='utf-8') as f:
                f.write(f'\n{member}\n')
    return dest


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('root')
    p.add_argument('id')
    p.add_argument('--solution', help='Optional business solution identifier')
    a = p.parse_args()
    try:
        print(create(a.root, a.id, a.solution))
    except (ValueError, OSError) as exc:
        p.exit(2, f'Workspace error: {exc}\n')
