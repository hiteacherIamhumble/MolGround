cot = """You are assigned with the following task and its requirement is listed follow. I will provide you the input at the end and you output the result on json format.
------------------------------------------------Start of the Task Description-----------------------------------------------------
________________________________________
Task: Identify Substructures, Extract Relevant Sentences, and Transform to SMILES
Description
1.	Sentence Extraction: Identify sentences that describe molecular substructures from the given multi-sentence caption.
2.	Substructure Named Entity Recognition (NER): Extract substructure entities from the identified sentences.
3.	SMILES Transformation: Convert each identified substructure into its corresponding SMILES representation.
The output should be a structured JSON representation of the identified sentences and substructures.
________________________________________
Input Format:
•	MID: Molecule ID
•	Given caption: A multi-sentence natural language description of the molecule's substructures and properties.
•	Given molecule SMILES: The full molecular SMILES representation.
•	Given molecule IUPAC: The full IUPAC name of the molecule.
Output Format:
A JSON object with the following structure:
```json
{
  "MID": "Molecule_ID",
  "Molecule": "Molecule_SMILES",
  "Relevant_Sentences": [
    {
      "sentence": "Extracted_sentence_containing_substructure",
      "substructures": [
        {"name": "substructure_name", "SMILES": "SMILES_representation"},
        ...
      ]
    }
  ]
}
```json
Workflow:
Step 1: Sentence Extraction
•	Identify and extract sentences that contain descriptions of molecular substructures.
•	Discard sentences that describe general molecular properties without mentioning specific substructures.
Step 2: Substructure Named Entity Recognition (NER)
•	Analyze the extracted sentences to identify substructure names.
•	Extract all relevant substructure entities.
Step 3: Chemistry Entity to SMILES Transformation
•	Convert each identified chemistry entity into its corresponding SMILES representation.
•	Use standard SMILES for common substructures or infer them based on the context.
Constraints:
•	Ensure that each identified substructure has a valid SMILES representation.
•	Handle ambiguous or unknown substructures by providing an explanation in the output.
•	Preserve the structure of the caption while isolating relevant chemical descriptions.
Example:
Input:
MID: "25_PCDTPT"
Given molecule SMILES: "CC1=CC(N(C(CCCCCCCC)CCCCCCCC)C2=C3C=CC(C4=CC=C(C5=CN=C(C6=CC=C(C)S6)C7=NSN=C75)S4)=C2)=C3C=C1"
Caption: "The molecule features a complex structure with two benzene rings and a thiophene ring. Thiadiazolopyridine exhibits aromaticity, granting it high chemical stability."
```json
{
  "MID": "25_PCDTPT",
  "Molecule": "CC1=CC(N(C(CCCCCCCC)CCCCCCCC)C2=C3C=CC(C4=CC=C(C5=CN=C(C6=CC=C(C)S6)C7=NSN=C75)S4)=C2)=C3C=C1",
  "Relevant_Sentences": [
    {
      "sentence": "The molecule features a complex structure with two benzene rings and a thiophene ring.",
      "substructures": [
        {"name": "benzene", "SMILES": "c1ccccc1"},
        {"name": "thiophene", "SMILES": "c1ccsc1"}
      ]
    },
    {
      "sentence": "Thiadiazolopyridine exhibits aromaticity, granting it high chemical stability.",
      "substructures": [
        {"name": "thiadiazolopyridine", "SMILES": "C1=CC=NC2=NSN=C12"}
      ]
    }
  ]
}
```json

## Your Task
Input:
IUPAC: {IUPAC}
SMILES: {SMILES}
Caption: {caption}
Output: """
