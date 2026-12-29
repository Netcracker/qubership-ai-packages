package shipping

import "testing"

func TestFee(t *testing.T) {
	tests := []struct {
		name                    string
		items                   int
		member, express, remote bool
		want                    int
	}{
		{name: "empty express order costs zero", items: 0, member: false, express: true, remote: false, want: 0},
		{name: "empty remote order costs zero", items: 0, member: false, express: false, remote: true, want: 0},
		{name: "empty member remote express order costs zero", items: 0, member: true, express: true, remote: true, want: 0},
		{name: "nine items pays base price", items: 9, member: false, express: false, remote: false, want: 5},
		{name: "single item express adds express to base", items: 1, member: false, express: true, remote: false, want: 8},
		{name: "single item remote adds remote to base", items: 1, member: false, express: false, remote: true, want: 7},
		{name: "nine items remote express adds both to base", items: 9, member: false, express: true, remote: true, want: 10},
		{name: "single item member remote pays remote only", items: 1, member: true, express: false, remote: true, want: 2},
		{name: "single item member express pays express only", items: 1, member: true, express: true, remote: false, want: 3},
		{name: "nine items member remote express pays both add-ons", items: 9, member: true, express: true, remote: true, want: 5},
		{name: "ten items waives base price", items: 10, member: false, express: false, remote: false, want: 0},
		{name: "ten items express pays express only", items: 10, member: false, express: true, remote: false, want: 3},
		{name: "nineteen items remote pays remote only", items: 19, member: false, express: false, remote: true, want: 2},
		{name: "ten items member waives base once", items: 10, member: true, express: false, remote: false, want: 0},
		{name: "ten items member remote pays remote only", items: 10, member: true, express: false, remote: true, want: 2},
		{name: "nineteen items member express still pays express", items: 19, member: true, express: true, remote: false, want: 3},
		{name: "nineteen items member remote express still pays both add-ons", items: 19, member: true, express: true, remote: true, want: 5},
		{name: "twenty items non-member express still pays express", items: 20, member: false, express: true, remote: false, want: 3},
		{name: "fifty items waives base price", items: 50, member: false, express: false, remote: false, want: 0},
		{name: "fifty items remote pays remote only", items: 50, member: false, express: false, remote: true, want: 2},
		{name: "fifty items remote express pays both add-ons", items: 50, member: false, express: true, remote: true, want: 5},
		{name: "twenty items member costs zero", items: 20, member: true, express: false, remote: false, want: 0},
		{name: "twenty items member remote pays remote only", items: 20, member: true, express: false, remote: true, want: 2},
		{name: "twenty items member express waives express", items: 20, member: true, express: true, remote: false, want: 0},
		{name: "twenty items member remote express waives express only", items: 20, member: true, express: true, remote: true, want: 2},
		{name: "fifty items member remote express waives express only", items: 50, member: true, express: true, remote: true, want: 2},
	}

	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			if got := Fee(tc.items, tc.member, tc.express, tc.remote); got != tc.want {
				t.Errorf("Fee(%d, %t, %t, %t) = %d, want %d", tc.items, tc.member, tc.express, tc.remote, got, tc.want)
			}
		})
	}
}
