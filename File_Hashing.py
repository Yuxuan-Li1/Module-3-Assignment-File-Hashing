import hashlib

#1.List the hash algorithms supported by the current Python
def list_algorithms():
    return sorted(hashlib.algorithms_available)

#2.Check if the specified hash algorithm is available
def is_supported_algorithm(algorithm):
    return algorithm in hashlib.algorithms_available

#3.Compute the hash value of the file
def compute_hash(file_path, algorithm="sha256"):
    #Read the file in chunks in binary mode and return a hexadecimal hash value.
    digest = hashlib.new(algorithm)
    with open(file_path, 'rb') as file_handles:
        while True:
            #Read up to 4096 bytes at a time and store them in a chunk.
            chunk = file_handles.read(4096)
            if not chunk:
                break
            digest.update(chunk)

    #SHAKE requires specifying the output length in bytes. 
    #The following 4 lines have been revised and supplemented by AI.
    if digest.name == "shake_128":
            return digest.hexdigest(32)
    if digest.name == "shake_256":
            return digest.hexdigest(64)   
    
    return digest.hexdigest()

#4.Save the hash value to the record file
def save_hash(hash_file, file_path, algorithm, hash_value):
    #hash_file：the file records hashes; file_path: the file to be hashed; algorithm: the hash algorithm used; hash_value: the computed hash value.
    record = f"{file_path}|{algorithm}|{hash_value}\n"
    with open(hash_file, "a",encoding="utf-8") as f:   
        f.write(record) 

#5.Read the hash records
def load_hashes(hash_file):
    records = {}
    with open(hash_file, "r", encoding="utf-8") as f:
        for line in f:
            #Remove trailing newline characters and split the line into three parts using '|' as the delimiter, starting from the right.
            parts = line.rstrip("\r\n").rsplit("|", 2) 
            if len(parts) == 3 and all(parts):
                #destructure the parts into file_path, algorithm, and hash_value
                file_path, algorithm, hash_value = parts
                #Standardized path syntax
                normalized_path = os.path.normcase(os.path.abspath(file_path))
                records[normalized_path, algorithm] = hash_value
    return records


#6.Compare the saved hash value with the current file's hash value
def compare_hash(hash_file, file_path, algorithm):
    records = load_hashes(hash_file)
    normalized_path = os.path.normcase(os.path.abspath(file_path))
    saved = records.get((normalized_path, algorithm))
    if saved is None:
        return False, f"No saved {algorithm} hash for '{file_path}'."

    current = compute_hash(file_path, algorithm)
    if saved == current:
        return True, f"Match: '{file_path}' ({algorithm})."
    return False, f"Mismatch: '{file_path}' differs from the saved {algorithm} hash."


#Command line interface
import argparse
import os
import sys

def build_parser():
    parser = argparse.ArgumentParser(description="Create and compare file hashes.")
    parser.add_argument("-f", "--file", help="Path to the file to hash.")
    parser.add_argument("-a", "--algorithm", type=str.lower, default="sha256",
                        help="Hash algorithm (default: sha256).")
    parser.add_argument("-hf", "--hashfile", default="hashes.txt",
                        help="Hash records file (default: hashes.txt).")
    parser.add_argument("-p", "--print", action="store_true",
                        help="Print the generated hash.")
    parser.add_argument("-s", "--save", action="store_true",
                        help="Append the generated hash to the records file.")
    parser.add_argument("-c", "--compare", action="store_true",
                        help="Compare the current file with its last saved hash.")
    parser.add_argument("--list-algorithms", action="store_true",
                        help="List the hash algorithms supported by this Python.")
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    #check algorithm
    if args.list_algorithms:
            for algorithm in list_algorithms():
                print(algorithm)
            return 0

    #check file
    if not args.file:
            parser.error("-f/--file is required unless you use --list-algorithms.")
    if not os.path.isfile(args.file):
            parser.error(f"Not a file: '{args.file}'.")
    if not is_supported_algorithm(args.algorithm):
            parser.error(f"Unsupported algorithm '{args.algorithm}'. Use --list-algorithms.")
    if args.compare and (args.print or args.save):
            parser.error("--compare cannot be used with --print or --save.")

    try:
            #compare hash
            if args.compare:
                matched, message = compare_hash(args.hashfile, args.file, args.algorithm)
                print(message)
                return 0 if matched else 1

            #compute hash
            hash_value = compute_hash(args.file, args.algorithm)
            if args.save:
                if os.path.exists(args.hashfile) and os.path.samefile(args.file, args.hashfile):
                    parser.error("The file to hash and the hash records file must be different.")
                save_hash(args.hashfile, os.path.abspath(args.file), args.algorithm, hash_value)
                
            #print hash / if not save --> print hash
            if args.print or not args.save:
                print(f"Hash value ({args.algorithm}): {hash_value}")

        #check error
        except (OSError, ValueError) as error:
            print(f"Error: {error}", file=sys.stderr)
            return 2
    
        return 0

#Use PowerShell to run the script.
if __name__ == "__main__":
    sys.exit(main())