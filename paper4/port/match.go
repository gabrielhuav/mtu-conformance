// Read a fixed RE on line one and one hex-encoded UTF-8 input per line.
package main

import (
	"bufio"
	"encoding/hex"
	"fmt"
	"os"
	"regexp"
	"unicode/utf8"
)

func main() {
	s := bufio.NewScanner(os.Stdin)
	if !s.Scan() {
		panic("missing pattern")
	}
	p := regexp.MustCompile(s.Text())
	w := bufio.NewWriter(os.Stdout)
	for s.Scan() {
		b, err := hex.DecodeString(s.Text())
		if err != nil || !utf8.Valid(b) {
			panic("invalid input")
		}
		if p.MatchString(string(b)) {
			fmt.Fprintln(w, "A")
		} else {
			fmt.Fprintln(w, "R")
		}
	}
	if err := s.Err(); err != nil {
		panic(err)
	}
	if err := w.Flush(); err != nil {
		panic(err)
	}
}
