# RANACE BETA-1 RC0 Experiment Mirror Manifest

- Source repository: `anjou1975ran-gif/LIHUOAISYS`
- Source branch: `ranace/beta1-rc0-contract-integration-20261224`
- Destination repository: `anjou1975ran-gif/LIHUO-LOCALITY-001`
- Destination branch: `ranace/beta1-rc0-experiment-mirror-20261224`
- Purpose: isolated experiment only; after validation, reconcile and return accepted changes to the private source repository.
- No MAIN branch modified.
- No production Host, live grant, or external dispatch.
- User explicitly authorized this mirror for experimentation on 2026-12-24.

All nine source files below were fetched from the private source branch and independently read back from this mirror branch. Git blob SHA equality was verified for every file.

| Source file | Mirrored file | Git blob SHA |
|---|---|---|
| RC0-CANDIDATE/beta1_contracts.py | RANACE_BETA1_RC0_MIRROR/beta1_contracts.py | d993fe4ebe26a9710afa49d296b4a6b41b6356d3 |
| RC0-CANDIDATE/test_beta1_contracts.py | RANACE_BETA1_RC0_MIRROR/test_beta1_contracts.py | 07d9fba6fef64b99eddfbc26d00b459010111580 |
| runtime/ranace_runtime.py | runtime/ranace_runtime.py | 02dc6b0f2697f40dea10a49ce976d62c51f2ed08 |
| runtime/test_ranace_runtime.py | runtime/test_ranace_runtime.py | b2d199494ffe0f7234226ca12d5798300eb7e440 |
| runtime/test_beta1_integration.py | runtime/test_beta1_integration.py | 978fc2ef11f8b25cf241329b1341660bdcf80191 |
| runtime/ranace_cli.py | runtime/ranace_cli.py | 836c9dde4c115ff7a26cc86072aaaad5c4de39d0 |
| runtime/test_cli.py | runtime/test_cli.py | 44884fcbecd862c5a7361923d634bf161bccd8fd |
| runtime/build_package.py | runtime/build_package.py | 900c6b51114d9ca0c53ec1e324850391b4806c3f |
| runtime/README.md | runtime/README.md | 3769241ce587e2e0c2e172bbd1f60599bb35913d |

The experiment workflow verifies these exact blob IDs before compile and test. The mirror copy is not a new source of truth; LIHUOAISYS remains canonical. Record run IDs, artifacts and findings in the private project task chain when complete.


Correction: beta contract test source was fixed to import `copy`; its canonical and mirrored blob is now `9f0e4cd3b1a0b844e9de1008949443401d0fed9e`. Workflow pin updated accordingly. Earlier CI failures are retained as evidence.
