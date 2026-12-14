"""Five executions of 'incipit'. Run: python examples/incipit.py -> incipit.svg"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from scriptorium.backends import nib
from scriptorium.glyphs.textualis import EXECUTIONS, word
from scriptorium.skeleton import sample
from scriptorium.svg import to_svg
from scriptorium.tools import RigidNib

U = 13.0                                  # sheet units per nib width
shapes, labels = [], []
for row, ex in enumerate(EXECUTIONS):
    y = 30 + row * 115
    for st in word("incipit", ex, unit=U, origin=(40, y)):
        shapes += nib.render(sample(st, 0, 0.4), RigidNib(U))
    labels.append((300, y + 2.2 * U, ex.name))
out = pathlib.Path(__file__).resolve().parents[1] / "incipit.svg"
out.write_text(to_svg(shapes, 760, 30 + 5 * 115, labels))
print("wrote", out)
