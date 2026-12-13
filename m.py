"""The letter m in Textura Quadrata, assembled from its bricks (letters.py): Stem + Arch +
Stem + Arch + Stem, on the default Hand."""
import letters

if __name__ == "__main__":
    letters.write_svg("m.svg", "m", anchors=False)
