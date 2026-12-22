import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [QUI, os.path.join(QUI, "..", "..", "simulatore2")]
