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

func TestFoldAppliesSimpleUpperThenLowerMapping(t *testing.T) {
	tests := []struct {
		name string
		in   string
		want string
	}{
		{"empty string is unchanged", "", ""},
		{"first ASCII capital is lowered", "A", "a"},
		{"last ASCII capital is lowered", "Z", "z"},
		{"ASCII neighbors of the letters are unchanged", "@[`{", "@[`{"},
		{"final sigma after an ASCII capital becomes sigma", "H\u03c2", "h\u03c3"},
		{"dotted capital I becomes one ASCII i", "\u0130", "i"},
		{"sharp s does not expand to ss", "\u00df", "\u00df"},
		{"capital outside the BMP is lowered", "\U00010400", "\U00010428"},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			if got := Fold(tt.in); got != tt.want {
				t.Errorf("Fold(%+q) = %+q, want %+q", tt.in, got, tt.want)
			}
		})
	}
}
