import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'lab1'))
from lab1.mathtool import main

if __name__ == '__main__':
    main()
