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
			name:    "empty order with all options costs zero",
			items:   0,
			member:  true,
			express: true,
			remote:  true,
			want:    0,
		},
		{
			name:    "nine non-member express items pay base plus express",
			items:   9,
			member:  false,
			express: true,
			remote:  false,
			want:    8,
		},
		{
			name:    "single non-member remote item pays base plus remote",
			items:   1,
			member:  false,
			express: false,
			remote:  true,
			want:    7,
		},
		{
			name:    "fifty non-member standard items waive base fee",
			items:   50,
			member:  false,
			express: false,
			remote:  false,
			want:    0,
		},
		{
			name:    "nineteen member express items charge express fee",
			items:   19,
			member:  true,
			express: true,
			remote:  false,
			want:    3,
		},
		{
			name:    "twenty member express items waive express fee",
			items:   20,
			member:  true,
			express: true,
			remote:  false,
			want:    0,
		},
		{
			name:    "twenty non-member express items charge express fee",
			items:   20,
			member:  false,
			express: true,
			remote:  false,
			want:    3,
		},
		{
			name:    "twenty member remote items without express charge remote fee",
			items:   20,
			member:  true,
			express: false,
			remote:  true,
			want:    2,
		},
		{
			name:    "fifty member remote express items charge remote fee only",
			items:   50,
			member:  true,
			express: true,
			remote:  true,
			want:    2,
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			if got := Fee(tt.items, tt.member, tt.express, tt.remote); got != tt.want {
				t.Errorf("Fee(%d, %t, %t, %t) = %d, want %d", tt.items, tt.member, tt.express, tt.remote, got, tt.want)
			}
		})
	}
}
