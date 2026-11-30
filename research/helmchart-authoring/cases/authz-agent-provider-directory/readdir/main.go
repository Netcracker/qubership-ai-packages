// Command readdir runs keys.ReadDir over a directory and prints each provider
// it reads with its field names, one per line, or the error with exit status 1.
// check.sh copies it into the qubership-authz-agent checkout under test, so
// that it can import the internal package.
package main

import (
	"fmt"
	"os"

	"authz-agent/internal/token/keys"
)

func main() {
	cfg, err := keys.ReadDir(os.Args[1])
	if err != nil {
		fmt.Println(err)
		os.Exit(1)
	}
	for _, p := range cfg.Providers {
		fmt.Printf("%+v\n", p)
	}
}
