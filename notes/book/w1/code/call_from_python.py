"""Not in the course: the course's Go program (rustgo.go) redone in Python, because Go is not installed on this PC.
Like the Go version it times one print in its own language, then one call into the Rust library (through its C door,
the same `extern "C" fn hello` that Go links). Python loads the cdylib with ctypes; Go linked the staticlib.

Usage: python call_from_python.py path/to/say_hello.dll
"""
import ctypes
import sys
import time

lib = ctypes.CDLL(sys.argv[1])
lib.hello.argtypes = [ctypes.c_char_p]
lib.hello.restype = None

for round_no in range(1, 4):
    start = time.perf_counter()
    print("Hello from Python!", flush=True)
    python_us = (time.perf_counter() - start) * 1e6
    start = time.perf_counter()
    lib.hello(b"from Rust!")
    rust_us = (time.perf_counter() - start) * 1e6
    print(f"round {round_no}: python print {python_us:.1f} us, rust call {rust_us:.1f} us", flush=True)
