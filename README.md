## Introduction: <br>
  Python code that can compute, print, save, and compare file hash values. <br>
  Default algorithm is SHA256. <br>
  Hash values will be saved to 'hash.txt' by default.

## Way to use:
  In folder contain 'File_Hashing.py', open Powershell to run the flowing code:
  
    python File_Hashing.py --help (list the way to use)
    python File_Hashing.py -f "file name" -p (print the hash)
    python File_Hashing.py -f "file name" -p (save the hash)
    python File_Hashing.py -f "file name" -p (print and save the hash)
  After save the hash:
  
    python File_Hashing.py -f "file name" -c (compare the file)
  Show supported algorithms:
  
    python File_Hashing.py --list-algorithms

## Imported modules:

    hashlib
    argparse
    os
    sys

## Reflection：
  The `build_parser()` function utilizes Python’s standard `argparse` library, making the script more convenient and efficient to use. I learned how a simple Boolean value from class could control something useful in my program.
