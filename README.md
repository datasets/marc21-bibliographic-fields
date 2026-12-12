MARC, the record format libraries have used since the 1960s, is still behind most of the world's library catalogues. Its bibliographic format has 248 fields in use, from 245 (the title) to 856 (a link to an online copy), and 2,833 subfield definitions. This dataset lists every field, subfield and indicator in MARC 21 for bibliographic data, current and obsolete, from the Library of Congress's field list.

## What stands out

- **Codes and notes dominate.** Of the 248 fields in use, 56 hold numbers and codes (0XX: control numbers, ISBNs, classification numbers) and 51 are notes (5XX); together that is two in five.
- **The format carries its history.** 41 fields and 57 subfields are marked obsolete, kept in the list so old records can still be read.
- **Field 856, for online copies, has the most subfields: 37.**

## Data

- `data/fields.csv`: one row per field: tag, name, whether it is repeatable, status (current, obsolete, local or US local), block and the number of subfields.
- `data/subfields.csv`: one row per subfield definition: field, code (the character after `$`), name, whether repeatable, whether obsolete.
- `data/indicators.csv`: one row per indicator value: field, first or second indicator, what it records, the value (`#` means blank) and its meaning.
- `data/blocks.csv`: current and obsolete fields in each block of tags (0XX to 8XX).

## Method

The Library of Congress's field list is a plain-text outline: each field with its indicators and subfield codes. It is parsed line by line. Codes for the kind of material a definition applies to, such as (BK) or (VM), are dropped from names. Two obsolete tags, 090 and 590, have two definitions each and appear twice; a few subfield codes and indicator values appear twice within a field (once obsolete, once redefined) and are numbered in order. The fixed-length control fields (Leader, 006, 007, 008) are listed, but their character positions are not.

## Source and licence

Library of Congress, Network Development and MARC Standards Office, [MARC 21 Format for Bibliographic Data: Field List](https://www.loc.gov/marc/bibliographic/ecbdlist.html), 1999 edition through Update No. 43 (November 2026), retrieved 12 December 2026; a copy is in `archive/`.

The list is published by the Library of Congress with no copyright notice and is a work of the US federal government, so we list it as public domain (`US-PD`). Credit: Library of Congress, MARC 21 Format for Bibliographic Data.

## Upkeep

Frozen snapshot of Update No. 43. The Library of Congress publishes updates about twice a year; `scripts/build.py` rebuilds the CSVs from a fresh copy of the list.
