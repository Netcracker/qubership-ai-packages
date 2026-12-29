package shipping

import "testing"

func TestFee(t *testing.T) {
	tests := []struct {
		name                    string
		items                   int
		member, express, remote bool
		want                    int
	}{
		{"empty order ignores surcharges", 0, false, true, true, 0},
		{"empty member order ignores surcharges", 0, true, true, true, 0},

		{"one item express", 1, false, true, false, 8},
		{"one item remote", 1, false, false, true, 7},
		{"one item remote express", 1, false, true, true, 10},
		{"nine items pay the base price", 9, false, false, false, 5},
		{"ten items waive the base price", 10, false, false, false, 0},
		{"ten items express", 10, false, true, false, 3},
		{"ten items remote", 10, false, false, true, 2},

		{"one item member express", 1, true, true, false, 3},
		{"one item member remote", 1, true, false, true, 2},
		{"one item member remote express", 1, true, true, true, 5},

		{"nineteen items member express is charged", 19, true, true, false, 3},
		{"twenty items member express is free", 20, true, true, false, 0},
		{"twenty items non-member express is charged", 20, false, true, false, 3},
		{"nineteen items member remote express", 19, true, true, true, 5},
		{"twenty items member remote express pays only remote", 20, true, true, true, 2},
		{"twenty items non-member remote express", 20, false, true, true, 5},
		{"twenty items member without surcharges", 20, true, false, false, 0},
		{"twenty items member remote", 20, true, false, true, 2},

		{"fifty items non-member", 50, false, false, false, 0},
		{"fifty items non-member express is charged", 50, false, true, false, 3},
		{"fifty items member express is free", 50, true, true, false, 0},
		{"fifty items member remote express pays only remote", 50, true, true, true, 2},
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
