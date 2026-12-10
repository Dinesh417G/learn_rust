// Not in the course: the course's rustgo.go without cgo (cgo needs gcc, which this PC does not have).
// Go loads the Rust cdylib at run time and calls `hello` through the same C door.
package main

import (
	"fmt"
	"os"
	"syscall"
	"time"
	"unsafe"
)

func main() {
	dll := syscall.NewLazyDLL(os.Args[1])
	hello := dll.NewProc("hello")
	name, _ := syscall.BytePtrFromString("from Rust!")
	if len(os.Args) > 2 && os.Args[2] == "avg" {
		// 10,000 of each, printed lines go to stdout, the result to stderr.
		const n = 10000
		start := time.Now()
		for i := 0; i < n; i++ {
			fmt.Println("Hello from GoLang!")
		}
		goAvg := time.Since(start) / n
		start = time.Now()
		for i := 0; i < n; i++ {
			hello.Call(uintptr(unsafe.Pointer(name)))
		}
		rustAvg := time.Since(start) / n
		fmt.Fprintf(os.Stderr, "average of %d: go print %v, rust call %v\n", n, goAvg, rustAvg)
		return
	}
	for round := 1; round <= 3; round++ {
		start := time.Now()
		fmt.Println("Hello from GoLang!")
		goPrint := time.Since(start)
		start2 := time.Now()
		hello.Call(uintptr(unsafe.Pointer(name)))
		rustCall := time.Since(start2)
		fmt.Printf("round %d: go print %v, rust call %v\n", round, goPrint, rustCall)
	}
}
