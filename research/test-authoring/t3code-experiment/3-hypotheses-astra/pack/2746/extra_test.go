package shipping

import "testing"

func TestFeeByOrderSizeAndOptions(t *testing.T) {
	tests := []struct {
		name    string
		items   int
		member  bool
		express bool
		remote  bool
		want    int
	}{
		{"empty order ignores express and remote", 0, false, true, true, 0},

		{"small order pays express on top of base", 1, false, true, false, 8},
		{"small order pays remote on top of base", 1, false, false, true, 7},
		{"small order pays base, express, and remote", 1, false, true, true, 10},
		{"nine items still pay base", 9, false, false, false, 5},

		{"ten items waive base", 10, false, false, false, 0},
		{"ten items pay express", 10, false, true, false, 3},
		{"ten items pay remote", 10, false, false, true, 2},
		{"twenty items without membership pay express", 20, false, true, false, 3},
		{"fifty items without membership pay express and remote", 50, false, true, true, 5},

		{"member with one item pays remote", 1, true, false, true, 2},
		{"member with nineteen items pays express", 19, true, true, false, 3},
		{"member with nineteen items pays express and remote", 19, true, true, true, 5},

		{"member with twenty items and no options pays nothing", 20, true, false, false, 0},
		{"member with twenty items pays remote", 20, true, false, true, 2},
		{"member with twenty items gets free express", 20, true, true, false, 0},
		{"member with twenty items pays only remote on remote express", 20, true, true, true, 2},
		{"member with fifty items pays only remote on remote express", 50, true, true, true, 2},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			if got := Fee(tt.items, tt.member, tt.express, tt.remote); got != tt.want {
				t.Errorf("Fee(items=%d, member=%t, express=%t, remote=%t) = %d, want %d",
					tt.items, tt.member, tt.express, tt.remote, got, tt.want)
			}
		})
	}
}
