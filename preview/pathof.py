import sys, hashlib
sys.path.insert(0, sys.argv[1])
import letters, pen
h = letters.Hand()
s, _, _ = letters.assemble(sys.argv[2], h, x0=30, baseline=200)
print(hashlib.sha1(pen.svg_path(pen.outline(s, h.nib())).encode()).hexdigest())
