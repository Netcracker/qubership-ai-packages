package legacyvalue

import (
	"testing"
	"unicode"
	"unicode/utf8"
)

func TestFoldCases(t *testing.T) {
	cases := []struct {
		name string
		in   string
		want string
	}{
		// Empty and ASCII boundary / position cases.
		{name: "empty", in: "", want: ""},
		{name: "ascii_nul", in: "\x00", want: "\x00"},
		{name: "ascii_del", in: "\x7f", want: "\x7f"},
		{name: "ascii_upper_A", in: "A", want: "a"},
		{name: "ascii_upper_Z", in: "Z", want: "z"},
		{name: "ascii_before_A", in: "@", want: "@"},
		{name: "ascii_after_Z", in: "[", want: "["},
		{name: "ascii_before_a", in: "`", want: "`"},
		{name: "ascii_after_z", in: "{", want: "{"},
		{name: "ascii_upper_at_end_A", in: "aA", want: "aa"},
		{name: "ascii_upper_at_end_Z", in: "abcZ", want: "abcz"},
		{name: "ascii_upper_in_middle", in: "aMb", want: "amb"},
		{name: "ascii_all_upper", in: "AZ", want: "az"},
		{name: "ascii_non_letters", in: "09_@[{`~", want: "09_@[{`~"},
		{name: "ascii_non_letters_trailing_upper", in: "09_@[{`~Z", want: "09_@[{`~z"},

		// Mixed ASCII and non-ASCII positions.
		{name: "ascii_lower_before_non_ascii", in: "a\u00c9", want: "a\u00e9"},
		{name: "ascii_upper_before_non_ascii_lower", in: "A\u00e9", want: "a\u00e9"},
		{name: "non_ascii_lower_before_ascii_upper", in: "\u00e9A", want: "\u00e9a"},
		{name: "ascii_upper_around_final_sigma", in: "A\u03c2Z", want: "a\u03c3z"},
		{name: "long_ascii_prefix_trailing_non_ascii", in: "hello_WORLD_\u03c2", want: "hello_world_\u03c3"},

		// ToLower(ToUpper(r)) differs from ToLower(r).
		{name: "greek_final_sigma", in: "\u03c2", want: "\u03c3"},
		{name: "greek_capital_sigma", in: "\u03a3", want: "\u03c3"},
		{name: "greek_small_sigma", in: "\u03c3", want: "\u03c3"},
		{name: "turkish_dotless_i", in: "\u0131", want: "i"},
		{name: "latin_long_s", in: "\u017f", want: "s"},
		{name: "micro_sign", in: "\u00b5", want: "\u03bc"},
		{name: "greek_beta_symbol", in: "\u03d0", want: "\u03b2"},
		{name: "long_s_with_dot_above", in: "\u1e9b", want: "\u1e61"},

		// Non-ASCII folding with UTF-8 byte-length changes and EqualFold differences.
		{name: "turkish_dotted_capital_I", in: "\u0130", want: "i"},
		{name: "kelvin_sign", in: "\u212a", want: "k"},
		{name: "angstrom_sign", in: "\u212b", want: "\u00e5"},
		{name: "latin_A_with_stroke_grows_utf8", in: "\u023a", want: "\u2c65"},
		{name: "latin_a_with_stroke", in: "\u2c65", want: "\u2c65"},

		// Simple 1-to-1 mappings preserve code-point count (unlike full case folding).
		{name: "sharp_s_unchanged", in: "\u00df", want: "\u00df"},
		{name: "capital_sharp_s_to_sharp_s", in: "\u1e9e", want: "\u00df"},
		{name: "fi_ligature_unchanged", in: "\ufb01", want: "\ufb01"},

		// Titlecase letters (Lt).
		{name: "dz_caron_upper", in: "\u01c4", want: "\u01c6"},
		{name: "dz_caron_title", in: "\u01c5", want: "\u01c6"},
		{name: "dz_caron_lower", in: "\u01c6", want: "\u01c6"},

		// Non-BMP (supplementary plane, 4-byte UTF-8) cased code points.
		{name: "deseret_upper", in: "\U00010400", want: "\U00010428"},
		{name: "deseret_lower", in: "\U00010428", want: "\U00010428"},

		// Unchanged / caseless non-ASCII and combining marks (no normalization).
		{name: "lowest_non_ascii_u0080", in: "\u0080", want: "\u0080"},
		{name: "already_lower_non_ascii", in: "\u00e9", want: "\u00e9"},
		{name: "nfd_lower_unchanged", in: "e\u0301", want: "e\u0301"},
		{name: "nfd_upper_folds_base_only", in: "E\u0301", want: "e\u0301"},
		{name: "cjk_unchanged", in: "\u65e5\u672c\u8a9e", want: "\u65e5\u672c\u8a9e"},
		{name: "emoji_unchanged", in: "\U0001f600", want: "\U0001f600"},
		{name: "replacement_char_valid_utf8", in: "\ufffd", want: "\ufffd"},
	}

	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			got := Fold(tc.in)
			if got != tc.want {
				t.Errorf("Fold(%q) = %q, want %q", tc.in, got, tc.want)
			}
			if !utf8.ValidString(got) {
				t.Errorf("Fold(%q) = %q is not valid UTF-8", tc.in, got)
			}
			if gotRunes, inRunes := utf8.RuneCountInString(got), utf8.RuneCountInString(tc.in); gotRunes != inRunes {
				t.Errorf("RuneCount(Fold(%q)) = %d, want %d", tc.in, gotRunes, inRunes)
			}
			if again := Fold(got); again != got {
				t.Errorf("Fold(Fold(%q)) = %q, want idempotent %q", tc.in, again, got)
			}
		})
	}
}

func TestFoldEquivalenceAndDistinctness(t *testing.T) {
	groups := []struct {
		name  string
		want  string
		forms []string
	}{
		{name: "latin_i_family", want: "i", forms: []string{"i", "I", "\u0130", "\u0131"}},
		{name: "latin_s_family", want: "s", forms: []string{"s", "S", "\u017f"}},
		{name: "latin_k_family", want: "k", forms: []string{"k", "K", "\u212a"}},
		{name: "greek_sigma_family", want: "\u03c3", forms: []string{"\u03a3", "\u03c3", "\u03c2"}},
		{name: "greek_mu_family", want: "\u03bc", forms: []string{"\u039c", "\u03bc", "\u00b5"}},
		{name: "a_ring_family", want: "\u00e5", forms: []string{"\u00c5", "\u00e5", "\u212b"}},
		{name: "sharp_s_family", want: "\u00df", forms: []string{"\u00df", "\u1e9e"}},
		{name: "dz_caron_family", want: "\u01c6", forms: []string{"\u01c4", "\u01c5", "\u01c6"}},
		{name: "deseret_long_i_family", want: "\U00010428", forms: []string{"\U00010400", "\U00010428"}},
	}

	for _, g := range groups {
		t.Run(g.name, func(t *testing.T) {
			for _, form := range g.forms {
				if got := Fold(form); got != g.want {
					t.Errorf("Fold(%q) = %q, want %q", form, got, g.want)
				}
			}
		})
	}

	distinct := [][2]string{
		{"\u00df", "ss"},
		{"\u1e9e", "ss"},
		{"\ufb01", "fi"},
		{"\u0130", "i\u0307"},
		{"\u00e9", "e\u0301"},
	}
	for _, pair := range distinct {
		if a, b := Fold(pair[0]), Fold(pair[1]); a == b {
			t.Errorf("Fold(%q) == Fold(%q) == %q, want distinct keys", pair[0], pair[1], a)
		}
	}
}

func TestFoldAllASCII(t *testing.T) {
	for b := byte(0); b < utf8.RuneSelf; b++ {
		wantByte := b
		if 'A' <= b && b <= 'Z' {
			wantByte = b + ('a' - 'A')
		}
		if gotRune := unicode.ToLower(unicode.ToUpper(rune(b))); gotRune != rune(wantByte) {
			t.Fatalf("ASCII sanity mismatch for 0x%02x: ToLower(ToUpper) = %U, want %U", b, gotRune, rune(wantByte))
		}
		in := string([]byte{b})
		want := string([]byte{wantByte})
		for _, pair := range [][2]string{
			{in, want},
			{"a" + in, "a" + want},
			{in + "a", want + "a"},
		} {
			if got := Fold(pair[0]); got != pair[1] {
				t.Errorf("Fold(%q) = %q, want %q", pair[0], got, pair[1])
			}
		}
	}
}

func TestFoldAllUnicodeCasedRunes(t *testing.T) {
	for r := rune(0); r <= unicode.MaxRune; r++ {
		if !utf8.ValidRune(r) {
			continue
		}
		up := unicode.ToUpper(r)
		wantRune := unicode.ToLower(up)
		if wantRune == r && up == r && unicode.ToLower(r) == r {
			continue
		}
		in := string(r)
		want := string(wantRune)
		got := Fold(in)
		if got != want {
			t.Errorf("Fold(%U) = %q, want %q", r, got, want)
		}
		if utf8.RuneCountInString(got) != 1 {
			t.Errorf("RuneCount(Fold(%U)) = %d, want 1", r, utf8.RuneCountInString(got))
		}
		if !utf8.ValidString(got) {
			t.Errorf("Fold(%U) = %q is not valid UTF-8", r, got)
		}
	}
}
