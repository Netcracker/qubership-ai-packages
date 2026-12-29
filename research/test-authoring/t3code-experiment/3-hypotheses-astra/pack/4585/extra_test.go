package shipping

import "testing"

func TestFee(t *testing.T) {
	tests := []struct {
		name    string
		items   int
		member  bool
		express bool
		remote  bool
		want    int
	}{
		{
			name:    "empty non-member order with express costs zero",
			items:   0,
			member:  false,
			express: true,
			remote:  false,
			want:    0,
		},
		{
			name:    "empty non-member order with remote costs zero",
			items:   0,
			member:  false,
			express: false,
			remote:  true,
			want:    0,
		},
		{
			name:    "empty member order with express and remote costs zero",
			items:   0,
			member:  true,
			express: true,
			remote:  true,
			want:    0,
		},
		{
			name:    "nine items for non-member pays base price",
			items:   9,
			member:  false,
			express: false,
			remote:  false,
			want:    5,
		},
		{
			name:    "one item for non-member with express adds express fee",
			items:   1,
			member:  false,
			express: true,
			remote:  false,
			want:    8,
		},
		{
			name:    "one item for non-member with remote adds remote fee",
			items:   1,
			member:  false,
			express: false,
			remote:  true,
			want:    7,
		},
		{
			name:    "nine items for non-member with express and remote adds both surcharges",
			items:   9,
			member:  false,
			express: true,
			remote:  true,
			want:    10,
		},
		{
			name:    "one item for member with express pays express fee",
			items:   1,
			member:  true,
			express: true,
			remote:  false,
			want:    3,
		},
		{
			name:    "one item for member with remote pays remote fee",
			items:   1,
			member:  true,
			express: false,
			remote:  true,
			want:    2,
		},
		{
			name:    "nine items for member with express and remote pays both surcharges",
			items:   9,
			member:  true,
			express: true,
			remote:  true,
			want:    5,
		},
		{
			name:    "ten items for non-member waives base price",
			items:   10,
			member:  false,
			express: false,
			remote:  false,
			want:    0,
		},
		{
			name:    "eleven items for non-member with express pays express fee",
			items:   11,
			member:  false,
			express: true,
			remote:  false,
			want:    3,
		},
		{
			name:    "nineteen items for non-member with remote pays remote fee",
			items:   19,
			member:  false,
			express: false,
			remote:  true,
			want:    2,
		},
		{
			name:    "ten items for member waives base price once",
			items:   10,
			member:  true,
			express: false,
			remote:  false,
			want:    0,
		},
		{
			name:    "nineteen items for member with express still pays express fee",
			items:   19,
			member:  true,
			express: true,
			remote:  false,
			want:    3,
		},
		{
			name:    "nineteen items for member with express and remote still pays both surcharges",
			items:   19,
			member:  true,
			express: true,
			remote:  true,
			want:    5,
		},
		{
			name:    "twenty items for non-member with express still pays express fee",
			items:   20,
			member:  false,
			express: true,
			remote:  false,
			want:    3,
		},
		{
			name:    "fifty items for non-member with express and remote pays both surcharges",
			items:   50,
			member:  false,
			express: true,
			remote:  true,
			want:    5,
		},
		{
			name:    "twenty items for member without surcharges costs zero",
			items:   20,
			member:  true,
			express: false,
			remote:  false,
			want:    0,
		},
		{
			name:    "twenty items for member with express waives express fee",
			items:   20,
			member:  true,
			express: true,
			remote:  false,
			want:    0,
		},
		{
			name:    "twenty-one items for member with express waives express fee",
			items:   21,
			member:  true,
			express: true,
			remote:  false,
			want:    0,
		},
		{
			name:    "twenty items for member with remote still pays remote fee",
			items:   20,
			member:  true,
			express: false,
			remote:  true,
			want:    2,
		},
		{
			name:    "twenty items for member with express and remote pays only remote fee",
			items:   20,
			member:  true,
			express: true,
			remote:  true,
			want:    2,
		},
		{
			name:    "fifty items for member with express and remote pays only remote fee",
			items:   50,
			member:  true,
			express: true,
			remote:  true,
			want:    2,
		},
	}

	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			if got := Fee(tc.items, tc.member, tc.express, tc.remote); got != tc.want {
				t.Errorf("Fee(%d, %t, %t, %t) = %d, want %d", tc.items, tc.member, tc.express, tc.remote, got, tc.want)
			}
		})
	}
}
