package shipping

import "testing"

func TestFeeEmptyOrder(t *testing.T) {
	cases := []struct {
		name    string
		member  bool
		express bool
		remote  bool
	}{
		{name: "standard", member: false, express: false, remote: false},
		{name: "remote", member: false, express: false, remote: true},
		{name: "express", member: false, express: true, remote: false},
		{name: "express_remote", member: false, express: true, remote: true},
		{name: "member", member: true, express: false, remote: false},
		{name: "member_remote", member: true, express: false, remote: true},
		{name: "member_express", member: true, express: true, remote: false},
		{name: "member_express_remote", member: true, express: true, remote: true},
	}

	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			if got := Fee(0, tc.member, tc.express, tc.remote); got != 0 {
				t.Errorf("Fee(0, %t, %t, %t) = %d, want 0", tc.member, tc.express, tc.remote, got)
			}
		})
	}
}

func TestFeeTiersAndOptions(t *testing.T) {
	cases := []struct {
		name     string
		minItems int
		maxItems int
		member   bool
		express  bool
		remote   bool
		want     int
	}{
		// 1..9 items: non-members pay base 5; express (+3) and remote (+2) apply.
		{name: "1_to_9/non_member/standard", minItems: 1, maxItems: 9, member: false, express: false, remote: false, want: 5},
		{name: "1_to_9/non_member/remote", minItems: 1, maxItems: 9, member: false, express: false, remote: true, want: 7},
		{name: "1_to_9/non_member/express", minItems: 1, maxItems: 9, member: false, express: true, remote: false, want: 8},
		{name: "1_to_9/non_member/express_remote", minItems: 1, maxItems: 9, member: false, express: true, remote: true, want: 10},

		// 1..9 items: members waive base; express (+3) and remote (+2) still apply.
		{name: "1_to_9/member/standard", minItems: 1, maxItems: 9, member: true, express: false, remote: false, want: 0},
		{name: "1_to_9/member/remote", minItems: 1, maxItems: 9, member: true, express: false, remote: true, want: 2},
		{name: "1_to_9/member/express", minItems: 1, maxItems: 9, member: true, express: true, remote: false, want: 3},
		{name: "1_to_9/member/express_remote", minItems: 1, maxItems: 9, member: true, express: true, remote: true, want: 5},

		// 10..19 items: base is waived for all; express (+3) and remote (+2) still apply.
		{name: "10_to_19/non_member/standard", minItems: 10, maxItems: 19, member: false, express: false, remote: false, want: 0},
		{name: "10_to_19/non_member/remote", minItems: 10, maxItems: 19, member: false, express: false, remote: true, want: 2},
		{name: "10_to_19/non_member/express", minItems: 10, maxItems: 19, member: false, express: true, remote: false, want: 3},
		{name: "10_to_19/non_member/express_remote", minItems: 10, maxItems: 19, member: false, express: true, remote: true, want: 5},
		{name: "10_to_19/member/standard", minItems: 10, maxItems: 19, member: true, express: false, remote: false, want: 0},
		{name: "10_to_19/member/remote", minItems: 10, maxItems: 19, member: true, express: false, remote: true, want: 2},
		{name: "10_to_19/member/express", minItems: 10, maxItems: 19, member: true, express: true, remote: false, want: 3},
		{name: "10_to_19/member/express_remote", minItems: 10, maxItems: 19, member: true, express: true, remote: true, want: 5},

		// 20..50 items: non-members waive base only; express (+3) and remote (+2) still apply.
		{name: "20_to_50/non_member/standard", minItems: 20, maxItems: 50, member: false, express: false, remote: false, want: 0},
		{name: "20_to_50/non_member/remote", minItems: 20, maxItems: 50, member: false, express: false, remote: true, want: 2},
		{name: "20_to_50/non_member/express", minItems: 20, maxItems: 50, member: false, express: true, remote: false, want: 3},
		{name: "20_to_50/non_member/express_remote", minItems: 20, maxItems: 50, member: false, express: true, remote: true, want: 5},

		// 20..50 items: members get free base and free express; remote (+2) still applies.
		{name: "20_to_50/member/standard", minItems: 20, maxItems: 50, member: true, express: false, remote: false, want: 0},
		{name: "20_to_50/member/remote", minItems: 20, maxItems: 50, member: true, express: false, remote: true, want: 2},
		{name: "20_to_50/member/express", minItems: 20, maxItems: 50, member: true, express: true, remote: false, want: 0},
		{name: "20_to_50/member/express_remote", minItems: 20, maxItems: 50, member: true, express: true, remote: true, want: 2},
	}

	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			for items := tc.minItems; items <= tc.maxItems; items++ {
				if got := Fee(items, tc.member, tc.express, tc.remote); got != tc.want {
					t.Fatalf("Fee(%d, %t, %t, %t) = %d, want %d", items, tc.member, tc.express, tc.remote, got, tc.want)
				}
			}
		})
	}
}
