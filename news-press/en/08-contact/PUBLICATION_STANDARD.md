# LIHUO Public-Document Publication Standard

**Document type:** External publication operating standard  
**Version:** V1.0  
**Scope:** Public statements, research introductions, and other formal public articles under the contact/publication area  
**Purpose:** Enable visitors in different languages to read and download formal Markdown documents directly, without repeated requests or re-sending.

---

## 1. Standard publication structure

Each formal public article must have its own directory containing at least:

- One formal Markdown document in the original language.
- Separate Markdown translation files for each target language.
- A clear `INDEX.md` identifying the title, version, date, original language, and reading/download entry for each language.

The top-level index must list the public documents. Both the top-level and article indexes should use clear visitor-oriented titles, such as:

> Read and download official LIHUO public documents

A README must not replace the formal article itself. A formal article must be an independently readable, retainable, and downloadable `.md` file.

## 2. Translation authority and fidelity

1. Once the author confirms the original text, that original is the sole content basis for translation.
2. AI produces the language versions from the original. The author is not required to review each foreign-language version personally.
3. The author must not be required to perform a formal line-by-line review in a language they do not know as a condition of every publication.
4. AI must faithfully preserve the original position, order of argument, material qualifications, tone, and allocation of responsibility.
5. A translation must not add facts, promises, legal effects, scientific endorsements, or promotional claims absent from the original.
6. If the original contains a material ambiguity, omission, or specialist concept that cannot be translated reliably, flag it and ask the author. Do not invent a completion.
7. A translation may be identified as AI-assisted. It must not be misrepresented as a human-certified or sworn translation.

## 3. AI quality checks before publication

The author is not required to review a language they do not know, but AI remains responsible for internal quality control:

- Every language version has the same document ID, version, and statement date.
- Title, section structure, paragraph order, and signature are complete.
- Names, project names, model numbers, figures, and specialist terms are consistent.
- Material claims, negations, conditions, reservations, and responsibility boundaries in the original are preserved.
- An author's hypothesis, viewpoint, or research claim is not rewritten as a fact generally accepted or proven.
- Language download links, relative paths, and GitHub source links work.
- The file can be read back without truncation, an empty file, or content in the wrong language.

These checks are AI's publication responsibility and should not be shifted to an author who cannot read the language.

## 4. Minimum identifying information for each document

Each language version should include:

- Formal document title.
- Document ID.
- Version number.
- Author / speaker.
- Project name.
- Publication date.
- Original language.
- Language of the current file.
- Explanation of translation and version relationships.

The original-language version controls meaning. If a semantic dispute arises, the original text prevails.

## 5. Public indexes and downloads

- Each article has its own index page.
- Each language provides direct reading and Markdown download links.
- The top-level index is updated as new public documents are added.
- Links use stable GitHub paths rather than temporary attachments.
- Internal documents, unpublished materials, and private information from other projects must not be mixed into the public-document collection.

## 6. Versions and corrections

- Do not overwrite or silently alter an author's published original text.
- When the original is revised, increment its version and regenerate affected translations.
- Translation corrections must retain traceable Git version history.
- When a translation error is found, correct it and record the change; do not shift the translation-review burden back to the author.

---

**Core principle: the author is responsible for confirming what they intend to say; AI is responsible for faithful translation, documentation, quality checks, and multilingual public access.**

The author should not have to repeat the same work or review languages they cannot read.
