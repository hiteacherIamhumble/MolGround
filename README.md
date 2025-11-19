# MolGround

A benchmark and training dataset for molecule grounding - linking natural language descriptions to specific molecular substructures at the atom level.

## Overview

MolGround contains **1,006 molecule grounding instances** with comprehensive annotations that map textual descriptions to precise atom-level locations within molecular structures.

**Availability**: Currently closed-source for internal research purposes. The dataset will be publicly released upon paper publication.

## Dataset Characteristics

See [example_compound_data_format.json](./example_compound_data_format.json) for a complete data sample.

### Data Format

Each molecule entry contains:
- **Basic Information**: Index, nickname, reference ID, IUPAC name, SMILES representation
- **Reference Caption**: Natural language description detailing molecular structure and properties
- **Ground Info**: Sentence-level grounding annotations with:
  - Extracted substructure names from text
  - Canonical chemical names
  - Substructure SMILES
  - **Atom-level grounding indices** - precise mapping to atoms in the molecule
  - Grounding visualization images
  - Quality evaluation flags

### Annotation Features

- **Sentence-level granularity**: Each sentence in the description is annotated separately
- **Multi-instance grounding**: Supports multiple occurrences of the same substructure (e.g., "four thiophene rings" mapped to four distinct atom groups)
- **Hierarchical structure recognition**: Captures both simple atoms (e.g., sulfur) and complex functional groups (e.g., 5-methyl-3-tetradecylthiophen-2-yl)
- **Flexible naming**: Maps informal descriptions (e.g., "long alkyl chains") to canonical chemical names (e.g., tetradecyl)

## Annotation Pipeline

![Annotation Workflow](./workflow_V2.png)

The dataset was created through a multi-stage annotation pipeline:

1. **Substructure Extraction**: Identify chemical substructure mentions from natural language descriptions
2. **Name Normalization**: Convert extracted names to canonical chemical nomenclature
3. **SMILES Mapping**: Associate substructures with their SMILES representations
4. **Atom Index Grounding**: Map each substructure to specific atom indices in the parent molecule
5. **Visual Verification**: Generate grounding visualization images for quality control

### Evaluation Flags

Each annotation includes comprehensive quality tracking:
- `instance_can_be_used`: Overall usability flag
- `grounding_has_evaluated`: Grounding accuracy verified
- `str2CheName_has_evaluated`: Name extraction verified
- `chemName2SMILE_has_evaluated`: SMILES mapping verified
- `evaluation_comments`: Reviewer notes

## Quality Assurance

All annotations have been **manually reviewed and corrected** to ensure high quality:
- Expert verification of atom-level grounding accuracy
- Validation of chemical name mappings
- Completeness checks for each sentence (`ground_is_completed` flag)
- Documentation of any edge cases or special considerations

## Potential Applications

- **Molecule understanding models**: Train models to ground textual descriptions to molecular structures
- **Chemistry-language alignment**: Develop better representations connecting chemical and linguistic modalities
- **Molecular retrieval**: Enable text-based queries for molecular substructures
- **Educational tools**: Create interactive learning materials for chemistry education
- **Drug discovery**: Assist in identifying molecules with specific structural features from textual descriptions
- **Evaluation benchmark**: Assess model capabilities in fine-grained molecule-text understanding

## Citation

*Citation information will be provided upon paper publication.*

## License

*License information will be provided upon public release.*

## Contact

For inquiries about the dataset, please contact the authors.
