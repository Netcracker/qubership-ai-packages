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
		{name: "empty non-member order with surcharges costs zero", items: 0, member: false, express: true, remote: true, want: 0},
		{name: "empty member order with surcharges costs zero", items: 0, member: true, express: true, remote: true, want: 0},
		{name: "nine items for non-member pays base price", items: 9, member: false, express: false, remote: false, want: 5},
		{name: "one item for non-member with express adds express fee", items: 1, member: false, express: true, remote: false, want: 8},
		{name: "one item for non-member with remote adds remote fee", items: 1, member: false, express: false, remote: true, want: 7},
		{name: "one item for non-member with express and remote adds both fees", items: 1, member: false, express: true, remote: true, want: 10},
		{name: "ten items for non-member waives base price", items: 10, member: false, express: false, remote: false, want: 0},
		{name: "ten items for non-member with remote waives base only", items: 10, member: false, express: false, remote: true, want: 2},
		{name: "fifty items for non-member with express still pays express", items: 50, member: false, express: true, remote: false, want: 3},
		{name: "one item for member with remote pays remote only", items: 1, member: true, express: false, remote: true, want: 2},
		{name: "nineteen items for member with express pays express", items: 19, member: true, express: true, remote: false, want: 3},
		{name: "nineteen items for member with express and remote pays both", items: 19, member: true, express: true, remote: true, want: 5},
		{name: "twenty items for member with express gets free express", items: 20, member: true, express: true, remote: false, want: 0},
		{name: "twenty items for member with express and remote pays remote only", items: 20, member: true, express: true, remote: true, want: 2},
		{name: "twenty items for member with remote only pays remote", items: 20, member: true, express: false, remote: true, want: 2},
		{name: "fifty items for member with express gets free express", items: 50, member: true, express: true, remote: false, want: 0},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			if got := Fee(tt.items, tt.member, tt.express, tt.remote); got != tt.want {
				t.Errorf("Fee(%d, %t, %t, %t) = %d, want %d", tt.items, tt.member, tt.express, tt.remote, got, tt.want)
			}
		})
	}
}
