#!/usr/bin/env python3
"""Compose a portable Cortext repository from shared base and one profile."""
from __future__ import annotations

import argparse
import hashlib
import json
import keyword
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
PLATFORMS = {
    'ios-swift': ('app/ios', 'core'),
    'android-kotlin': ('app/android', 'core'),
    'cross-platform': ('app/shared', 'app/ios', 'app/android', 'core'),
}
SKIP = {'.git', '__pycache__', '.pytest_cache', '.DS_Store'}
LINKS = '''
## Project Workflow

- [Agent instructions](AGENTS.md): repository ground rules and required checks.
- [High-level design](specs/HLD.md): design entry point and supporting specifications.
- [Roadmap](docs/roadmap.md): future ideas, intended outcomes and tentative priorities.
- [Implementation plan](docs/implementation-plan.md): durable delivery and next steps.
- [Decision records](specs/decisions/): choices, rationale and consequences.
- [Shared convention](docs/work-tracking.md): responsibilities and transient handoffs.
'''


def source_files(directory: Path) -> list[Path]:
    return sorted(p for p in directory.rglob('*')
                  if p.is_file() and not any(part in SKIP for part in p.relative_to(directory).parts))


def command(cwd: Path, *args: str) -> str:
    # A caller may itself be running inside a Git hook or another worktree.
    # Start with the generated repository's own index, object store and refs.
    env = os.environ.copy()
    for key in ('GIT_DIR', 'GIT_COMMON_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE',
                'GIT_OBJECT_DIRECTORY', 'GIT_ALTERNATE_OBJECT_DIRECTORIES',
                'GIT_QUARANTINE_PATH', 'GIT_NAMESPACE', 'GIT_SHALLOW_FILE'):
        env.pop(key, None)
    if args[0] == 'gh':
        env.update(GH_HOST='github.com', GH_PROMPT_DISABLED='1')
    try:
        result = subprocess.run(args, cwd=cwd, env=env, capture_output=True,
                                encoding='utf-8', errors='replace', check=True)
    except FileNotFoundError as error:
        raise ValueError(f'{args[0]} is required for this operation') from error
    except subprocess.CalledProcessError as error:
        raise ValueError(f'{args[0]} {args[1]} failed: {error.stderr.strip()}') from error
    return result.stdout.strip()


def publish_private(destination: Path, repository: str, commit: str) -> None:
    url = f'https://github.com/{repository}'
    command(destination, 'gh', 'repo', 'create', repository, '--private')
    info = json.loads(command(destination, 'gh', 'repo', 'view', url,
                              '--json', 'nameWithOwner,isEmpty,visibility'))
    if (not isinstance(info, dict) or str(info.get('nameWithOwner')).casefold() != repository.casefold()
            or info.get('visibility') != 'PRIVATE' or info.get('isEmpty') is not True):
        raise ValueError('Unable to verify an empty private repository at the requested destination')
    command(destination, 'git', 'remote', 'add', 'origin', url + '.git')
    push_urls = command(destination, 'git', 'remote', 'get-url', '--push', '--all', 'origin').splitlines()
    expected = {url + '.git', f'git@github.com:{repository}.git',
                f'ssh://git@github.com/{repository}.git'}
    if len(push_urls) != 1 or push_urls[0] not in expected:
        raise ValueError('The configured push destination differs from the verified GitHub repository')
    # Push exactly the captured baseline. The empty lease also rejects a branch
    # created between the GitHub check and this push.
    command(destination, 'git', 'push', '--no-follow-tags', '--force-with-lease=refs/heads/main:',
            'origin', f'{commit}:refs/heads/main')
    command(destination, 'git', 'branch', '--set-upstream-to=origin/main', 'main')


def write_files(directory: Path, output: dict[str, bytes]) -> None:
    for name, raw in output.items():
        target = directory / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as stream:
            stream.write(raw)


def scaffold(profile: str, slug: str, destination: Path, *, platform: str | None = None,
             display_name: str | None = None, package_name: str | None = None,
             template_root: Path = ROOT, init_git: bool = True,
             github_private: str | None = None) -> dict:
    if profile not in {'component', 'mobile', 'go'}:
        raise ValueError('Unknown profile')
    if not re.fullmatch(r'[a-z][a-z0-9]*(?:-[a-z0-9]+)*', slug):
        raise ValueError('Slug must be lowercase words separated by hyphens')
    package = package_name or slug.replace('-', '_')
    if profile == 'component' and (not package.isidentifier() or keyword.iskeyword(package)):
        raise ValueError('Package name must be a Python identifier')
    if profile == 'mobile' and platform not in PLATFORMS:
        raise ValueError('Mobile profile requires a supported platform')
    if profile != 'mobile' and platform is not None:
        raise ValueError('Only the mobile profile takes a platform')
    if profile != 'component' and package_name is not None:
        raise ValueError('Package name applies only to the component profile')
    if github_private is not None:
        if not init_git:
            raise ValueError('Private GitHub publication requires local Git initialization')
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_][A-Za-z0-9_.-]*', github_private):
            raise ValueError('Use OWNER/REPO for the private GitHub destination')
    if destination.is_symlink():
        raise ValueError('Destination cannot be a symlink')
    if destination.exists() and (not destination.is_dir() or any(destination.iterdir())):
        raise ValueError('Refusing to write into a non-empty destination')
    tokens = {
        '{{component_slug}}': slug, '{{package_name}}': package,
        '{{Component Name}}': display_name or slug,
        '{{app_slug}}': slug, '{{App Name}}': display_name or slug,
        '{{platform_profile}}': platform or '',
        '{{display_name_python}}': repr(display_name or slug),
        '{{display_name_toml}}': json.dumps(display_name or slug, ensure_ascii=False).replace('\x7f', '\\u007f'),
    }

    def render(text: str) -> str:
        for token, value in tokens.items():
            text = text.replace(token, value)
        return text

    output: dict[str, bytes] = {}
    manifest = []
    for layer in ('base', f'profiles/{profile}'):
        directory = template_root / layer
        for source in source_files(directory):
            relative = source.relative_to(directory)
            if relative.parts[0] == 'profiles':
                continue
            if source.is_symlink():
                raise ValueError('Template symlinks are unsupported')
            raw = source.read_bytes()
            manifest.append({'path': f'{layer}/{relative.as_posix()}',
                             'sha256': hashlib.sha256(raw).hexdigest()})
            name = render(relative.as_posix())
            try:
                value = render(raw.decode('utf-8')).encode('utf-8')
            except UnicodeDecodeError:
                value = raw
            if name in output:
                if name != 'AGENTS.md':
                    raise ValueError(f'Profile collides with shared file: {name}')
                value = output[name] + b'\n' + value
            output[name] = value
    if profile == 'mobile':
        source = template_root / 'profiles/mobile/profiles' / str(platform) / 'README.md'
        raw = source.read_bytes()
        manifest.append({'path': f'profiles/mobile/profiles/{platform}/README.md',
                         'sha256': hashlib.sha256(raw).hexdigest()})
        output['profile/README.md'] = render(raw.decode()).encode()
        for layout in PLATFORMS[str(platform)]:
            output[f'{layout}/.gitkeep'] = b''
    output['specs/decisions/.gitkeep'] = b''
    output['README.md'] += LINKS.encode()
    version = (template_root / 'VERSION').read_text().strip()
    manifest.append({'path': 'VERSION', 'sha256': hashlib.sha256(version.encode()).hexdigest()})
    generator = template_root / 'scripts/scaffold.py'
    manifest.append({'path': 'scripts/scaffold.py',
                     'sha256': hashlib.sha256(generator.read_bytes()).hexdigest()})
    preimage = json.dumps(sorted(manifest, key=lambda x: x['path']),
                          sort_keys=True, separators=(',', ':')).encode()
    provenance = {'format_version': 1, 'template': 'cortext-repo-templates',
                  'template_version': version, 'profile': profile, 'platform': platform,
                  'source_digest': hashlib.sha256(preimage).hexdigest()}
    output['.cortext-template.json'] = (json.dumps(provenance, indent=2, sort_keys=True) + '\n').encode()
    # Validate all rendered paths before any output is created.
    for name in output:
        path = Path(name)
        if path.is_absolute() or '..' in path.parts or '{{' in name:
            raise ValueError('Invalid rendered template path')
    if init_git:
        destination.mkdir(parents=True, exist_ok=True)
        # Prepare the root commit in isolation. If Git or signing/author setup
        # fails, the destination is empty and the same command can be retried.
        with TemporaryDirectory(prefix='.cortext-init-', dir=destination) as tmp:
            work = Path(tmp)
            write_files(work, output)
            command(work, 'git', 'init', '--initial-branch=main')
            command(work, 'git', '--literal-pathspecs', 'add', '--', *sorted(output))
            command(work, 'git', 'commit', '-m', 'Initialize project from Cortext template')
            commit = command(work, 'git', 'rev-parse', 'HEAD')
            tracked = command(work, 'git', 'ls-tree', '-r', '-z', '--name-only', commit)
            if set(tracked.rstrip('\0').split('\0')) != output.keys():
                raise ValueError('Initial commit differs from the generated file list')
            write_files(destination, output)
            (work / '.git').rename(destination / '.git')
        if github_private:
            try:
                publish_private(destination, github_private, commit)
            except ValueError as error:
                raise ValueError(f'Local main baseline {commit[:12]} is ready at {destination}. '
                                 f'GitHub setup for {github_private} did not finish. '
                                 f'Check the remote before retrying publication. {error}') from error
    else:
        write_files(destination, output)
    return provenance


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('profile', choices=['component', 'mobile', 'go'])
    parser.add_argument('slug')
    parser.add_argument('destination', type=Path)
    parser.add_argument('--platform', choices=sorted(PLATFORMS))
    parser.add_argument('--display-name')
    parser.add_argument('--package-name')
    setup = parser.add_mutually_exclusive_group()
    setup.add_argument('--no-git', action='store_true', help='Generate only the template files')
    setup.add_argument('--github-private', metavar='OWNER/REPO',
                       help='Create a new private GitHub repository and push the initial main commit')
    args = parser.parse_args()
    try:
        result = scaffold(args.profile, args.slug, args.destination,
                          platform=args.platform, display_name=args.display_name,
                          package_name=args.package_name, init_git=not args.no_git,
                          github_private=args.github_private)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
