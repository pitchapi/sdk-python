# Releasing `pitchapi` to PyPI

## Trusted publishing, no token

Uploads go through PyPI's trusted publisher. PyPI trusts `release.yml` running on
`pitchapi/sdk-python` and issues that job a short-lived credential for one run, so
there is no API token in the repository, in CI secrets, or on any machine. Losing
a laptop cannot block a release, and there is nothing to rotate.

Setup, once per project — `pitchapi` on PyPI and again on TestPyPI:

| Field | Value |
|---|---|
| Owner | `pitchapi` |
| Repository | `sdk-python` |
| Workflow | `release.yml` |
| Environment | `pypi` (and `testpypi` on the rehearsal) |

The environment name is not decoration: it has to match the `environment:` of the
publishing job, or PyPI refuses the exchange. If the job is renamed, the workflow
filename changes, or the project is moved, the publisher must be re-registered —
nothing in the workflow can fix it from this side.

A trusted-publisher upload attaches a PEP 740 attestation automatically, so the
release page publishes the repository and the workflow that built it. That is the
point now: the source is public. It is also the exact opposite of the original
setup, where the repository was private and the attestation was suppressed to keep
its name and owner off the page.

## If you need to publish by hand

There is no stored token, so a local upload means creating one deliberately:
pypi.org → Account settings → API tokens → add a **project-scoped** token for
`pitchapi`, upload, then revoke it. Treat that as a break-glass path, not the
routine — the routine is a tag.

```bash
rm -rf dist && python -m build --outdir dist
twine check dist/*
twine upload dist/*        # username __token__, password the token
```

Rehearsing on TestPyPI first is worth it for a metadata change:

```bash
twine upload --repository testpypi dist/*
```

Verify before telling anyone:

```bash
pip install pitchapi       # in a throwaway venv
```

## What the published package does and does not say

`[project.urls]` lists the public repository and its issue tracker, which is the
point: someone arriving from PyPI can read the code the package claims to be.
`Homepage`, `Documentation` and `Changelog` point at `pitchapi.dev` pages.

Keep these true:

- `authors` is the organisation, not a person, and carries no email.
- `[tool.hatch.build.targets.sdist]` lists its contents explicitly, so a file
  dropped into this directory later (notes, this runbook) does not ship by
  accident. Anything you want published has to be added there deliberately.
- No personal address in any URL, author field or artifact. The repository is
  public; a maintainer's mailbox is still not the project's contact point —
  `sdk@pitchapi.dev` is.

Two things PyPI still exposes, which are account decisions rather than package
ones:

- **The maintainer username is public** on the project page; the publishing
  account is `pitchapi`, which matches the organisation.
- The account email is required and verified but is **not** shown publicly.

`pitchapi.dev` appears as the homepage, so whatever its WHOIS record says is
reachable from the package. Check that the domain has privacy protection.

## Releasing

1. Bump `__version__` in `src/pitchapi/__init__.py`. That is the only place a
   version is written — `pyproject.toml` reads it via `[tool.hatch.version]`, and
   it is also what the client reports as its `User-Agent`.
2. Commit, tag, push:

   ```bash
   git tag v0.1.9
   git push origin v0.1.9
   ```

`release.yml` refuses to publish when the tag disagrees with `__version__`. A
`workflow_dispatch` run publishes the same build to TestPyPI instead.

## If something is wrong after upload

A PyPI version is immutable, and a deleted version's number can never be reused.
Fix forward: bump the version and tag again. Never try to re-upload one.
