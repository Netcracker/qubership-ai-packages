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

func TestFoldCaseMappings(t *testing.T) {
	for _, tc := range []struct {
		name, in, want string
	}{
		{"first ASCII capital", "A", "a"},
		{"last ASCII capital", "Z", "z"},

		// These are already lowercase, so toLowerCase alone would keep them.
		{"final sigma folds to sigma", "\u03C2", "\u03C3"},
		{"dotless i folds to i", "\u0131", "i"},
		{"long s folds to s", "\u017F", "s"},

		// Full case mappings would change the number of code points.
		{"capital I with dot folds to one code point", "\u0130", "i"},
		{"sharp s does not expand", "\u00DF", "\u00DF"},

		{"supplementary code point", "\U00010400", "\U00010428"},
		{"ASCII around non-ASCII", "A\u03A3\u03C2Z", "a\u03C3\u03C3z"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			if got := Fold(tc.in); got != tc.want {
				t.Errorf("Fold(%+q) = %+q, want %+q", tc.in, got, tc.want)
			}
		})
	}
}
