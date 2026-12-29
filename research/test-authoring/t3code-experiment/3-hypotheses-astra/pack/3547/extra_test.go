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
		{name: "empty string is unchanged", in: "", want: ""},
		{name: "ASCII A folds to a", in: "A", want: "a"},
		{name: "ASCII Z folds to z", in: "Z", want: "z"},
		{name: "ASCII at sign before A is unchanged", in: "@", want: "@"},
		{name: "ASCII left bracket after Z is unchanged", in: "[", want: "["},
		{name: "ASCII nul boundary is unchanged", in: "\x00", want: "\x00"},
		{name: "ASCII del boundary is unchanged", in: "\x7f", want: "\x7f"},
		{name: "trailing ASCII uppercase folds", in: "aZ", want: "az"},
		{name: "ASCII non-letters stay unchanged alongside uppercase", in: "@A[a`z{09", want: "@a[a`z{09"},
		{name: "first non-ASCII code point is unchanged", in: "\u0080", want: "\u0080"},
		{name: "Greek final sigma folds to medial sigma", in: "\u03c2", want: "\u03c3"},
		{name: "Greek capital sigma folds to medial sigma", in: "\u03a3", want: "\u03c3"},
		{name: "Latin long s folds to ASCII s", in: "\u017f", want: "s"},
		{name: "micro sign folds to Greek small mu", in: "\u00b5", want: "\u03bc"},
		{name: "dotless small i folds to ASCII i", in: "\u0131", want: "i"},
		{name: "dotted capital I folds to ASCII i", in: "\u0130", want: "i"},
		{name: "German sharp s does not expand", in: "\u00df", want: "\u00df"},
		{name: "capital sharp S folds to sharp s", in: "\u1e9e", want: "\u00df"},
		{name: "Kelvin sign folds to ASCII k", in: "\u212a", want: "k"},
		{name: "titlecase digraph folds to lowercase", in: "\u01c5", want: "\u01c6"},
		{name: "non-cased multibyte runes are unchanged", in: "日\ufffd😀", want: "日\ufffd😀"},
		{name: "uppercase ASCII before non-ASCII folds both", in: "A\u00e9", want: "a\u00e9"},
		{name: "lowercase ASCII before non-ASCII folds non-ASCII", in: "a\u00c9", want: "a\u00e9"},
		{name: "non-ASCII before uppercase ASCII folds both", in: "\u00e9A", want: "\u00e9a"},
	}

	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			if got := Fold(tc.in); got != tc.want {
				t.Errorf("Fold(%q) = %q, want %q", tc.in, got, tc.want)
			}
		})
	}
}

func TestFoldSupplementaryCasedRuneFoldsToLowercase(t *testing.T) {
	const in = "\U00010400"
	const want = "\U00010428"
	if got := Fold(in); got != want {
		t.Errorf("Fold(%q) = %q, want %q (Fold defines per-code-point simple toLower(toUpper), unlike Java UTF-16 equalsIgnoreCase)", in, got, want)
	}
}

func TestFoldASCIIFastPathMatchesGeneralPath(t *testing.T) {
	const nonASCII = "日"
	for b := 0; b < utf8.RuneSelf; b++ {
		in := string([]byte{byte(b)})
		got := Fold(in) + nonASCII
		want := Fold(in + nonASCII)
		if got != want {
			t.Errorf("Fold(%q)+%q = %q, want Fold(%q) = %q", in, nonASCII, got, in+nonASCII, want)
		}
	}
}
