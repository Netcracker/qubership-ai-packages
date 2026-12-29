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

import "testing"

func TestFoldMapsEachCodePointToLowerOfUpper(t *testing.T) {
	tests := []struct {
		name string
		in   string
		want string
	}{
		{"first ASCII uppercase letter", "A", "a"},
		{"last ASCII uppercase letter", "Z", "z"},
		{"dotless i after ASCII uppercase goes through I", "A\u0131", "ai"},
		{"dotted capital I has a one-to-one lowercase", "\u0130", "i"},
		{"sharp s does not expand to ss", "\u00df", "\u00df"},
		{"letter outside the BMP", "\U00010400", "\U00010428"},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			if got := Fold(tt.in); got != tt.want {
				t.Errorf("Fold(%+q) = %+q, want %+q = toLower(toUpper(c)) for each code point, simple mappings",
					tt.in, got, tt.want)
			}
		})
	}
}
