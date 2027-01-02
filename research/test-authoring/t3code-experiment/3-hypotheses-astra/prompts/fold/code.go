// Copyright 2024-2026 Netcracker Technology Corporation
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at
//
//     http://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS,
// WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
// See the License for the specific language governing permissions and
// limitations under the License.

package legacyvalue

import (
	"strings"
	"unicode"
	"unicode/utf8"

)

// Fold returns the key under which two strings are equal exactly when Java's
// String.equalsIgnoreCase holds for them: each code point c becomes
// toLowerCase(toUpperCase(c)), with Unicode's simple, one-to-one case
// mappings, so the length in code points never changes.
func Fold(s string) string {
	upper := false
	for i := 0; i < len(s); i++ {
		c := s[i]
		if c >= utf8.RuneSelf {
			return strings.Map(func(r rune) rune {
				return unicode.ToLower(unicode.ToUpper(r))
			}, s)
		}
		upper = upper || 'A' <= c && c <= 'Z'
	}
	if !upper {
		return s
	}
	// In ASCII, a letter folds to its lowercase and nothing else changes.
	return strings.ToLower(s)
}
