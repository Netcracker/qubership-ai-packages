package shipping

import "testing"

func TestFee(t *testing.T) {
	tests := []struct {
		name                    string
		items                   int
		member, express, remote bool
		want                    int
	}{
		{name: "empty order ignores surcharges", items: 0, express: true, remote: true, want: 0},
		{name: "nine items still pay the base price", items: 9, want: 5},
		{name: "express adds to the base price", items: 1, express: true, want: 8},
		{name: "remote adds to the base price", items: 1, remote: true, want: 7},
		{name: "member pays for express below twenty items", items: 19, member: true, express: true, want: 3},
		{name: "member gets free express from twenty items", items: 20, member: true, express: true, want: 0},
		{name: "non-member pays for express at twenty items", items: 20, express: true, want: 3},
		{name: "member with free express still pays for remote", items: 50, member: true, express: true, remote: true, want: 2},
		{name: "free express gives no discount without express", items: 20, member: true, remote: true, want: 2},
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
