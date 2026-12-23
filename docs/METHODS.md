# Methods

The caller supplies explicit relative paths and human-written role/description metadata. The implementation rejects duplicates, path traversal, absolute paths and symlinks. SHA-256 is calculated over raw bytes and records are sorted by relative path. Verification rebuilds records and compares them with the trusted manifest. Evidence records omit file contents, but metadata are not necessarily anonymous. Evidence IDs are stable for an unchanged ordered file set, not persistent identifiers across changes.

This is a local illustrative workflow for trusted directories and manifests, not a security sandbox. It does not protect against concurrent modification of files, authenticate manifests or validate scientific claims. No model or API is used. All example inputs and outputs are generated from fictional values.
