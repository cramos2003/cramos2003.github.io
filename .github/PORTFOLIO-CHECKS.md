# Portfolio PR checks

The **Portfolio checks** workflow runs on PRs targeting `main` and pushes to `main`.
The PR's **Checks** tab lists two independent jobs:

- **Static site and workflow checks:** checks internal file references and same-page
  anchors, duplicate IDs, insecure URLs, unsafe new-tab links, remote scripts and
  inline event attributes. Node parses tracked JavaScript and inline scripts
  without executing them. `actionlint` validates workflows.
- **Secret scan:** Gitleaks checks the current tracked snapshot, plus the commits
  introduced by each PR (including a secret added and removed in that branch).
  Values are redacted in logs. Do not post a detected credential in the PR; revoke
  or rotate a real credential and remove it from the proposed changes.

Run the dependency-free site checks locally with Python 3.9+ and Node:

```sh
python3 -B -m unittest discover -s .github/checks -v
python3 -B .github/checks/check_site.py
```

Checkout is pinned to a full commit, downloaded scanner binaries are version- and
SHA-256-pinned, and the workflow uses read-only permissions with no deployment
steps or repository secrets. To update a pin, verify it against the corresponding
upstream release and update the version, digest, and comment together as applicable.

The repository currently has no package manifest or lockfile. These checks do not
claim dependency-CVE coverage, complete browser security validation, a historical
secret audit, or production hosting/header coverage. If packages are introduced,
add the ecosystem's dependency advisory check. For enforced checks, a repository
administrator can mark the two job names above as required on `main` after a
successful run; this PR does not change repository settings.
