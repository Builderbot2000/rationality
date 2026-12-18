# Working in this repository

## Agda files and their reading copies

- Every `.agda` file is the authority. Read the Agda for rigorous definitions.
- Every `.agda` file has a plain-language reading copy beside it, with the same name and a `.md` extension, written for the project owner to read without parsing code.
- The reading copy's header records the SHA-256 of the `.agda` file it translates. Whenever you change an `.agda` file, update its reading copy in the same commit so that it says what the new code says, and update the recorded hash.
- Run `tools/check-translations.sh` before committing; it must report every reading copy as OK.
- Reading copies explain; they never add content the Agda file lacks. If the two disagree, the Agda file is right.
- Write reading copies in full sentences and ordinary words. Explain any technical term the first time it appears.
