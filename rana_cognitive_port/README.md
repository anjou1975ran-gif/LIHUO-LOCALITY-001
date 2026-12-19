# RANA Cognitive Port｜Increment 002 Exact-Source Test Mirror

This branch is an isolated public test mirror for the RANA Cognitive Port Increment 002 prototype.

## Source authority

Source repository: `anjou1975ran-gif/LIHUOAISYS`
Source branch: `rana/cognitive-port-contract-20261220`

The workflow verifies the exact Git blob identities of:
- `cognitive_port.py`
- `test_cognitive_port.py`
- `cognitive_resource.schema.json`
- `requirements-dev.txt`

The source files are mirrored byte-for-byte. A blob mismatch fails before compilation or tests.

## Runtime

- GitHub-hosted `ubuntu-22.04`
- Python 3.12
- Pinned `jsonschema==4.24.0`
- `py_compile` followed by the 30-test unittest suite
- Execution log uploaded as a 90-day Actions artifact

## Isolation and limits

- This branch is separate from `main`.
- It does not change or test the Locality Kernel.
- It does not authenticate Actors, issue grants, read private memories, invoke methods/equipment, access Host/Provider services, or perform live side effects.
- A PASS proves only that these exact prototype blobs compile and pass this test suite in the stated environment.
- It does not establish RANA Core integration, production readiness, independent E3 review, or deployment.
