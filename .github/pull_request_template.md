## Description
Briefly describe the change and its rationale.

## Related Issues
Closes #(issue number)

## Type of Change
- [ ] Bug fix (non-breaking change which fixes an issue)
- [ ] New feature (non-breaking change which adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update
- [ ] Cryptographic / Security update

## Verification Checklist
- [ ] Local test suite passes with coverage gate (`pytest tests/ -v --cov=imprint --cov-fail-under=80`)
- [ ] Static security analysis passes (`bandit -r src/ -ll -x src/imprint/tests`)
- [ ] Dependency audit passes (`pip-audit`)
- [ ] Cross-platform POSIX path normalization (`.as_posix()`) and UTF-8 I/O preserved
- [ ] No private keys, vaults, or `IMPRINT-PRIVATE/` artifacts included
- [ ] Canonicalization (RFC 8785) and signature compatibility (RFC 8032 / `fixtures/v0.2.0`) verified
- [ ] Documentation updated (`docs/`, `CHANGELOG.md`, or `README.md` as applicable; `mkdocs build --strict` passes)
- [ ] Contribution complies with the [Apache License 2.0](LICENSE) and [Code of Conduct](CODE_OF_CONDUCT.md)
