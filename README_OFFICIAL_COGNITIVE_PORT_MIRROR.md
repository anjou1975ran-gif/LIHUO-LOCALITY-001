# Official RANA Cognitive Port Exact-Source Mirror

This branch mirrors the official source branch byte-for-byte for independent test execution.

- Official repository: `anjou1975ran-gif/LIHUOAISYS`
- Official branch: `rana/cognitive-port-contract-20261220`
- Source branch HEAD at mirror creation: `a1c076a952acb8569392b15ebcb009a6ba28d23d`

## Four-blob source manifest

| Official source path | Mirror path | Blob SHA |
|---|---|---|
| `理火工程部/RANA/A-NH-CLEAN/cognitive_port.py` | `rana_cognitive_port_official/cognitive_port.py` | `9d2bb20d978d7375fd58a012930264e0bd6b45e2` |
| `理火工程部/RANA/A-NH-CLEAN/test_cognitive_port.py` | `rana_cognitive_port_official/test_cognitive_port.py` | `affa907420af41439618a694f530b8e78df533c6` |
| `理火工程部/RANA/A-NH-CLEAN/cognitive_resource.schema.json` | `rana_cognitive_port_official/cognitive_resource.schema.json` | `2d47c5f19cc39cf15bccd7ce8f12a1a8666fd648` |
| `理火工程部/RANA/A-NH-CLEAN/requirements-dev.txt` | `rana_cognitive_port_official/requirements-dev.txt` | `a2066096ac21fb1b2ef77e1222a247bc1472e765` |

The workflow fetches the official branch at runtime and compares both official and mirror blobs against this manifest before tests. A source branch change must cause a visible failure until the manifest is reviewed and deliberately updated.

## Scope

This is an isolated test mirror. It does not modify the official source branch, authorize a PR, integrate with RanaCore, authenticate Actors, issue grants, access private memories, invoke resources, or deploy a runtime.
