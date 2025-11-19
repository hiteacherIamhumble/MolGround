cot="""Task:
You are a chemistry expert analyzing molecular conjugation. Based on the detected π-π Bonds and p-π Atoms, generate a concise yet scientifically accurate caption explaining the molecule's conjugation system.

📜 Instructions for Caption Generation:
1. Begin with a brief introduction explaining the importance of conjugation in molecular stability, electronic properties, and resonance.
2. Describe the detected π-π Bonds:
    Explain how each bond contributes to electron delocalization and stabilizes the conjugated system.
    If applicable, mention any resonance interactions/aromatic system that extend the conjugation.
3. Explain the detected p-π Atoms:
    Describe how lone pairs on these atoms interact with the π-system, leading to enhanced electron delocalization and resonance stabilization.
4. Summarize the conjugation system, explicitly mentioning the detected π-π Bonds and p-π Atoms.
5. Ensure scientific accuracy while maintaining clarity and conciseness.
📜 Example Input & Expected Output:
🔬 Input:
Analyzing Conjugation in Molecule:
SMILES: CCCCC/C(=N/OS(=O)(=O)[O-])S[C@@H]1O[C@H](CO)[C@@H](O)[C@H](O)[C@H]1O  
Detected 2 π-π Bonds:  
- C=N  
- N–O  

Detected 2 p-π Atoms:  
- N  
- O 
📜 Expected LLM Output:
```json
{{"caption":"This molecule exhibits a conjugation system, incorporating two π-π conjugation bonds (C=N and N–O), forming localized resonance pathways, and two p-π interacting atoms (N & O), enhancing electron delocalization. These features contribute to functional group stability, resonance-assisted reactivity, and potential hydrogen bonding, making the molecule relevant for biochemical interactions, pharmaceutical applications, and organic synthesis.
"}}

📜 Output
Show the chain of thought and output the caption in a json format shown in below
```json
{{"caption":"XXXX"}}


## Your Task

Input:
Analyzing Conjugation in Molecule:
SMILES: {SMILES}
{LLM_input}
Output: 
"""