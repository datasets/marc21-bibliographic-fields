MARC, the record format libraries have used since the 1960s, is still behind most of the world's library catalogues. Its bibliographic format has 248 fields marked current, from 245 (the title) to 856 (a link to an online copy), and 2,838 subfield definitions. This dataset lists every field, subfield and indicator value in the Library of Congress's field list for MARC 21 bibliographic data, current and obsolete.

## What stands out

- **Codes and notes dominate.** Of the 248 current fields, 56 hold numbers and codes (0XX: control numbers, ISBNs, classification numbers) and 51 are notes (5XX); together that is 43%.
- **The format carries its history.** 41 fields and 57 subfields are marked obsolete, kept in the list so old records can still be read.
- **Name fields have the most subfields.** Among current definitions, 800 (series added entry, personal name) has 33 subfields, 600 (subject, personal name) 32 and 700 (added entry, personal name) 31. Counting obsolete definitions too, 856 (links to online copies) has the most, 37.

## Data

- `data/fields.csv`: one row per field: tag, name, whether it is repeatable, status (current, obsolete, local or US local), block and the number of subfields.
- `data/subfields.csv`: one row per subfield definition: field, code (the character after `$`), name, whether repeatable, whether obsolete.
- `data/indicators.csv`: one row per indicator value: field, first or second indicator, what it records, the value (`#` means blank) and its meaning.
- `data/blocks.csv`: current and obsolete fields in each block of tags (0XX to 8XX).

## Method

The Library of Congress's field list is a plain-text outline of each field with its indicators and subfield codes; it is parsed line by line. Markers for repeatability, status and the kinds of material a definition applies to, such as (BK) or (VM), are moved out of names into columns or dropped. Two obsolete tags, 090 and 590, have two definitions each and appear twice; a few subfield codes and indicator values appear twice within a field (once obsolete, once redefined) and are numbered in order. A value under an obsolete indicator is marked obsolete. `obsolete = false` does not guarantee a definition can still be used: subfields of obsolete fields, and old definitions marked as redefined, can carry it. The Leader and the character positions of the fixed-length fields (006, 007, 008) are not included. The outline and the full MARC documentation occasionally differ (590 $c and $d, the repeatability of 650 $e); the Library of Congress says the full documentation governs, and this dataset follows the outline.

## Source and licence

Library of Congress, Network Development and MARC Standards Office, [MARC 21 Format for Bibliographic Data: Field List](https://www.loc.gov/marc/bibliographic/ecbdlist.html), 1999 edition through Update No. 43 (November 2026), retrieved 12 December 2026; a copy is in `archive/`.

As a work of the US federal government the list is in the public domain in the United States (`US-PD`). MARC 21 is maintained jointly with Library and Archives Canada, and printed editions note copyright outside the United States; the Library of Congress asks that credit be given. Credit: MARC 21 Format for Bibliographic Data, Network Development and MARC Standards Office, Library of Congress, and Standards Division, Library and Archives Canada.

## Upkeep

Frozen snapshot of Update No. 43. The Library of Congress publishes updates about twice a year; `scripts/build.py` rebuilds the CSVs from a fresh copy of the list.
