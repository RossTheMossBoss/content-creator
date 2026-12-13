"""Run every test:  python -I tests/run.py [--fast]      --fast skips the ones that open the real apps"""
import os, sys, unittest

if "--fast" in sys.argv:
    os.environ["SKIP_APPS"] = "1"
sys.dont_write_bytecode = True
suite = unittest.defaultTestLoader.discover(os.path.dirname(os.path.abspath(__file__)))
sys.exit(not unittest.TextTestRunner(verbosity=2 if "-v" in sys.argv else 1, warnings="ignore").run(suite).wasSuccessful())
