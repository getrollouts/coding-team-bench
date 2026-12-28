import sys
print("sys.argv:", sys.argv)
print("len(sys.argv):", len(sys.argv))

if len(sys.argv) >= 4:
    print("input_dir:", sys.argv[1])
    print("output_dir:", sys.argv[2])
else:
    print("Not enough arguments!")
