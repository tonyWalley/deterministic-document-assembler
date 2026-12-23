# Release audit (work in progress)

- Public-facing source is a new generic implementation rather than a direct copy of private UPAE implementation.
- Repository currently private; no public release approved.
- No license granted yet; owner must approve a license.
- CI runs tests on Python 3.11. Add Python 3.12/3.13 matrix and packaging verification before release.
- Review source history and any copied assets before changing visibility.
- Confirm ownership and rights to publish, including employer-related IP boundaries.
- Address unbounded inputs and crash-atomic output before advertising hostile-input safety.
- Confirm README examples and installation on a clean host.
