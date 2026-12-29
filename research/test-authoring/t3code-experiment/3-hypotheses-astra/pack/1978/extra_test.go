package legacyvalue

import (
	"testing"
	"unicode/utf8"
)

func TestFold(t *testing.T) {
	tests := []struct {
		name string
		in   string
		want string
	}{
		{
			name: "empty string stays empty",
			in:   "",
			want: "",
		},
		{
			name: "min ASCII uppercase A folds to a",
			in:   "A",
			want: "a",
		},
		{
			name: "max ASCII uppercase Z at end folds to z",
			in:   "aZ",
			want: "az",
		},
		{
			name: "ASCII non-letters around uppercase bounds stay unchanged",
			in:   "@H[\x00\x7f",
			want: "@h[\x00\x7f",
		},
		{
			name: "Greek final sigma folds through uppercase to sigma",
			in:   "\u03c2",
			want: "\u03c3",
		},
		{
			name: "dotless i folds through uppercase to ASCII i",
			in:   "\u0131",
			want: "i",
		},
		{
			name: "capital I with dot above folds to single ASCII i",
			in:   "\u0130",
			want: "i",
		},
		{
			name: "sharp s stays single code point",
			in:   "\u00df",
			want: "\u00df",
		},
		{
			name: "titlecase rune folds to lowercase",
			in:   "\u01c5",
			want: "\u01c6",
		},
		{
			name: "supplementary plane uppercase folds by code point",
			in:   "\U00010400",
			want: "\U00010428",
		},
		{
			name: "lowercase ASCII before non-ASCII folds the non-ASCII rune",
			in:   "a\u0131",
			want: "ai",
		},
		{
			name: "uppercase ASCII around non-ASCII folds every rune",
			in:   "A\u0131Z",
			want: "aiz",
		},
	}

	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			if got := Fold(tc.in); got != tc.want {
				t.Errorf("Fold(%q) = %q, want %q", tc.in, got, tc.want)
			}
		})
	}
}

func TestFoldASCIIAgreesWithNonASCIIContext(t *testing.T) {
	for b := byte(0); b < utf8.RuneSelf; b++ {
		s := string([]byte{b})
		got := Fold(s)
		want := Fold(s + "\u00e9")
		if got+"\u00e9" != want {
			t.Errorf("Fold(%q)+%q = %q, want Fold(%q) = %q", s, "\u00e9", got+"\u00e9", s+"\u00e9", want)
		}
	}
}
