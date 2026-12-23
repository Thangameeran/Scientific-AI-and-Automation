# Scientific AI and Automation

A small, AI-assisted Python demonstration of research artifact provenance, deterministic manifests and metadata-only evidence inventories for local scientific workflows. The example files and results are entirely fictional; this is not original manuscript code, nor a deployed AI agent or a scientific claim verifier.

## Quick start

Python 3.10+; standard library only. Run from the repository root:

```bash
python3 -m unittest discover -s tests -v
python3 examples/generate_synthetic.py
python3 src/provenance.py build --root examples/synthetic_inputs --entries examples/synthetic_entries.json --out results/synthetic_demo
python3 src/provenance.py verify --root examples/synthetic_inputs --manifest results/synthetic_demo/manifest.json
```

## Outputs

- `manifest.json`: explicit file list, role, size and SHA-256 checksum.
- `evidence_index.json`: metadata records with stable IDs for the same sorted file list.
- `validation.json`: local integrity check results.

The code makes no network calls, executes no external analysis commands and does not invoke a language model. The example generator produces four invented values and their arithmetic summary.

## Research context

[Public EBV foundation-model atlas](https://github.com/Thangameeran/EBV-foundation-model-atlas) is a separate original research resource. This repository does not copy its code or source data.

## Confidentiality and limitations

Only explicit allowlisted files are read for hashing. An evidence index can still reveal sensitive filenames, descriptions and hashes; review it before any sharing. Do not use private research files or patient data in public demonstrations. The verifier detects changes relative to a trusted manifest; it does not establish scientific correctness, authorship, completeness of an entire directory, or authenticity of the manifest itself. Licensing is pending author approval.
