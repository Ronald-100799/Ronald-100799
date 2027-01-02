"""Build structures from sequence, verify the formula against the published one, draw a clean PNG.
Usage: python3 -I build/molecules.py OUTDIR"""
import sys, os
from rdkit import Chem
from rdkit.Chem import Draw, rdMolDescriptors as D
from rdkit.Chem.Draw import rdMolDraw2D
SIDE = {"A":"C","R":"CCCNC(=N)N","N":"CC(N)=O","D":"CC(=O)O","Q":"CCC(N)=O","E":"CCC(=O)O","H":"Cc1cnc[nH]1",
        "I":"[C@@H](C)CC","L":"CC(C)C","K":"CCCCN","M":"CCSC","F":"Cc1ccccc1","S":"CO","T":"[C@@H](C)O","W":"Cc1c[nH]c2ccccc12",
        "Y":"Cc1ccc(O)cc1","V":"C(C)C","C":"CS"}
def res(a):
    if a == "G": return "NCC(=O)"
    if a == "U": return "NC(C)(C)C(=O)"          # Aib
    if a == "k":                                  # Lys with semaglutide's side chain on the ε-amine
        acyl = "C(=O)COCCOCCNC(=O)COCCOCCNC(=O)CC[C@H](NC(=O)" + "C" * 16 + "C(=O)O)C(=O)O"
        return f"N[C@@H](CCCCN{acyl})C(=O)"
    return f"N[C@@H]({SIDE[a]})C(=O)"
def peptide(seq): return "".join(res(a) for a in seq) + "O"
# semaglutide: H-Aib-EGTFTSDVSSYLEGQAA-K(side chain)-EFIAWLVRGRG
MOLS = {"semaglutide": (peptide("HUEGTFTSDVSSYLEGQAAkEFIAWLVRGRG"), "C187H291N45O59"),
        "leucine": ("CC(C)C[C@@H](C(=O)O)N", "C6H13NO2"),
        "isoleucine": ("CC[C@H](C)[C@@H](C(=O)O)N", "C6H13NO2"),
        "valine": ("CC(C)[C@@H](C(=O)O)N", "C5H11NO2"),
        "glycine": ("C(C(=O)O)N", "C2H5NO2")}
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for name, (smi, want) in MOLS.items():
    m = Chem.MolFromSmiles(smi); f = D.CalcMolFormula(m)
    print(name, f, "OK" if f == want else f"MISMATCH (want {want})", round(D.CalcExactMolWt(m), 2))
    W, H = (1600, 1000) if name == "semaglutide" else (900, 700)
    from rdkit.Chem import rdDepictor; rdDepictor.SetPreferCoordGen(True); rdDepictor.Compute2DCoords(m)
    if name == "semaglutide":                       # stand the long chain upright for a 9:16 frame
        c = m.GetConformer()
        for i in range(m.GetNumAtoms()):
            q = c.GetAtomPosition(i); c.SetAtomPosition(i, (q.y, -q.x, 0))
        W, H = 1000, 1500
    d = rdMolDraw2D.MolDraw2DCairo(W, H); o = d.drawOptions()
    o.clearBackground = False; o.bondLineWidth = 3 if name != "semaglutide" else 2; o.minFontSize = 24 if name != "semaglutide" else 13; o.padding = 0.03
    o.updateAtomPalette({6: (1, 1, 1), 7: (0.55, 0.75, 1), 8: (1, 0.45, 0.45), 16: (1, 0.85, 0.3)}); o.setBackgroundColour((0, 0, 0, 0))
    o.setSymbolColour((1, 1, 1)); o.addStereoAnnotation = False
    d.DrawMolecule(m); d.FinishDrawing(); open(f"{out}/{name}.png", "wb").write(d.GetDrawingText())
