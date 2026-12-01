# Releasing `pitchapi` to PyPI

## Provenance

The first releases uploaded with an API token and `attestations: false`, because
the source lived in a private repository: a PEP 740 attestation rendered on the
release page publishes the owner and the repository name, and that repository was
meant to stay unlinked from the package.

That constraint is gone. The source is public at
[`github.com/pitchapi/sdk-python`](https://github.com/pitchapi/sdk-python), and
provenance is now the thing worth having — a signed statement that the wheel on
PyPI was built from this repository by this workflow, which PyPI renders next to
the download as a trust signal and as a link back to the code.

**Switching to Trusted Publishing is the recommended next step.** It stores no
long-lived secret and it is what actually emits the attestation:

1. On PyPI: project → Publishing → add a trusted publisher — owner `pitchapi`,
   repository `sdk-python`, workflow `release.yml`, environment `pypi`.
2. The same on TestPyPI, with environment `testpypi`.
3. Delete `PYPI_API_TOKEN` and `TEST_PYPI_API_TOKEN`, then set `id-token: write`
   and `attestations: true` in `release.yml`.

Until that is configured, `release.yml` uploads with the token, so the secrets
must exist — otherwise the run fails at the upload step and publishes nothing,
which is the intended failure mode.

## What the published package does and does not say

`[project.urls]` lists the public repository and its issue tracker. That is the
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

## First release, by hand

The safest first upload is a local one — no secret ever reaches the repository.

```bash
rm -rf dist && python -m build --outdir dist
twine check dist/*
```

Rehearse on TestPyPI, then publish:

```bash
twine upload --repository testpypi dist/*
twine upload dist/*
```

Username is `__token__` and the password is the token itself. Prefer
`~/.pypirc` (chmod 600) or the `TWINE_PASSWORD` environment variable over
typing it where a shell records history.

Verify the result before telling anyone:

```bash
pip install pitchapi          # in a throwaway venv
```

Then replace the account-wide token with a **project-scoped** one and delete the
first.

## Later releases, from CI

Add the project-scoped token as the repository secret `PYPI_API_TOKEN` (and
`TEST_PYPI_API_TOKEN` for rehearsals), then:

1. Bump `__version__` in `src/pitchapi/__init__.py`. That is the only place a
   version is written — `pyproject.toml` reads it via `[tool.hatch.version]`,
   and it is also what the client reports as its `User-Agent`.
2. Commit, tag, push:

   ```bash
   git tag v0.1.9
   git push origin v0.1.9
   ```

`release.yml` refuses to publish when the tag disagrees with `__version__`.
Without the secrets it fails at the upload step and publishes nothing.

## If something is wrong after upload

A PyPI version is immutable, and a deleted version's number can never be reused.
Fix forward: bump the version and tag again. Never try to re-upload one.
