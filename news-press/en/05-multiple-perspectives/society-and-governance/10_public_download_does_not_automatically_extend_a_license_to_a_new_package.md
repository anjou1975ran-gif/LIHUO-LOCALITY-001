# Public Download Does Not Automatically Extend an Older License to a New Package

Software and AI packages may be publicly downloadable, but public availability does not grant every possible usage right. When a product is repackaged, combined with other components, given a different version label, or accompanied by different license documents, the package identity, version, licensed subject matter, and actual scope of the rights granted by the licensor must be checked separately.

LIHUO Fireseed provides a concrete example. LICENSE V1.0 identifies Fireseed Baby V0.1.1 as the licensed version. It grants worldwide free commercial use and research, while prohibiting modification of the original package. The license also excludes the LIHUO OS, Protocol, training manual, private research materials, and other independent publications.

A later public download page introduces the LIHUOOS V1.5.2 document package and the incremental Fireseed Baby V0.2.1 update. That page expressly states that the commercial-use, modification, and redistribution license for V0.1.1 does not automatically extend to the new package, and that the rights scope of the new version remains to be clarified. The new package's version files likewise state that its license scope has not been established by the older license.

These documents should be read together. Section 9 of the older LICENSE also contains language extending the license to later official versions of the same product identity. Whether the new package remains within that same licensed product identity therefore cannot be inferred from a filename or a single paragraph alone. It should remain an open rights-scope question rather than being resolved unilaterally in either the broadest or narrowest direction.

## What must be checked when reviewing version and license scope?

- **Licensed subject matter:** Does the license cover one file, a package, a product identity, or a set of versions?
- **Version identification:** Are the product version, package version, OS version, and versions of included documents consistent?
- **Rights holder and authority:** Does the licensor own, or have authority to grant, rights in each included material?
- **Scope of changes:** Is the new version a later official version of the same product, or a bundle containing a new OS, Protocol, manual, or other independent materials?
- **Relationship between old and new terms:** Is there an explicit new license, supplemental grant, or version-applicability statement?
- **Redistribution conditions:** Must the license be included, source information retained, or the original package kept unchanged?

Until the scope of rights is clearly confirmed, it is possible to record public availability, file hashes, and version information accurately. Those facts must not be represented as proof that worldwide free commercial use, modification, or redistribution has been granted.

**Public availability is a file status; receiving a license is a legal status. They must be checked separately.**

## Position and evidentiary boundary

This article summarizes a method for checking licenses for versioned software and records the version-scope differences in LIHUO's public Fireseed materials. It does not adjudicate the final license effect for V0.2.1. Until explicit human authorization and a version-scope document are available, commercial use and redistribution rights for that package should remain marked UNKNOWN / HOLD.

## Source materials

- `structural_philosophy/fireseed/LICENSE.md`
- `structural_philosophy/fireseed/LICENSE_STATUS.md`
- `structural_philosophy/fireseed/README.md`
- `structural_philosophy/fireseed/START_HERE.md`
- `structural_philosophy/fireseed/VERSION`
- `structural_philosophy/fireseed/dist/火種寶寶_V0.2.1.zip.sha256`

*This is a governance perspective on version and license scope, not a substitute for legal advice or explicit human authorization.*
