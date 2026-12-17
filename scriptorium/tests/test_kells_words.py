"""The Kells word boxes (data/kells/f0*_words.json) are well formed and keyed to the fit."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from calibration.kells import fit_8v as F  # noqa: E402
from calibration.kells.insular_init import INIT  # noqa: E402

FOLIOS = ["f008v", "f009r", "f009v", "f010r", "f010v", "f011r"]


def test_boxes_well_formed():
    for folio in FOLIOS:
        lines = json.load(open(ROOT / "data" / "kells" / f"{folio}_lines.json"))
        n_lines = len(lines)
        seen = set()
        for which in ("train", "test"):
            for line, x0, x1, keys in F.words(folio, which):
                assert 1 <= line <= n_lines, (folio, line)
                assert 0 <= x0 < x1, (folio, line, keys)
                assert keys, (folio, line)
                assert (line, x0) not in seen, (folio, line, x0)
                seen.add((line, x0))


def test_train_lines_above_test_lines():
    """Train is the upper lines, test the lower: no test word is seen by the shape fit."""
    for folio in FOLIOS:
        train = {w[0] for w in F.words(folio, "train")}
        test = {w[0] for w in F.words(folio, "test")}
        assert max(train) < min(test), folio


def test_keys_have_glyphs():
    for folio in FOLIOS:
        for which in ("train", "test"):
            for *_, keys in F.words(folio, which):
                missing = [k for k in keys if k not in INIT]
                assert not missing, (folio, keys, missing)


def test_et_sign_only_for_the_word_et_or_final_et():
    """& is the word et, or word-final -et (10v appar&, seder&: the user's reading); within a
    word e+t is the joined form %. Word boxes may run et into the next word, so & stands at
    the start of a box or at its end, never inside."""
    for folio in FOLIOS:
        for which in ("train", "test"):
            for *_, keys in F.words(folio, which):
                assert "&" not in keys[1:-1], (folio, keys)
