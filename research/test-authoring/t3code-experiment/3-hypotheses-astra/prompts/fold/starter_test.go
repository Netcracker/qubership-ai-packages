package legacyvalue
import "testing"
func TestStarter(t *testing.T) {
    for _, row := range [][2]string{{"abc","abc"},{"Hi","hi"},{"É","é"}} {
        if got := Fold(row[0]); got != row[1] { t.Errorf("Fold(%q) = %q, want %q",row[0],got,row[1]) }
    }
}
