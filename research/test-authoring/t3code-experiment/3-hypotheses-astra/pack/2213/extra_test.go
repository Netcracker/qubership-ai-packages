package shipping

import "testing"

func TestFeeCombinesWaiversAndSurcharges(t *testing.T) {
	tests := []struct {
		name                    string
		items                   int
		member, express, remote bool
		want                    int
	}{
		{"empty order ignores surcharges", 0, false, true, true, 0},
		{"nine items pay base and both surcharges", 9, false, true, true, 10},
		{"twenty items without membership pay express", 20, false, true, false, 3},
		{"member with nineteen items pays express", 19, true, true, false, 3},
		{"member with twenty items gets free express", 20, true, true, false, 0},
		{"member with fifty items by remote express pays remote only", 50, true, true, true, 2},
		{"member with twenty items and no express pays remote", 20, true, false, true, 2},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			if got := Fee(tt.items, tt.member, tt.express, tt.remote); got != tt.want {
				t.Errorf("Fee(%d, member=%t, express=%t, remote=%t) = %d, want %d",
					tt.items, tt.member, tt.express, tt.remote, got, tt.want)
			}
		})
	}
}
