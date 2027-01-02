package shipping
import "testing"
func TestStarter(t *testing.T) {
    if got := Fee(0,false,false,false); got != 0 { t.Errorf("empty order costs %d, want 0", got) }
    if got := Fee(1,false,false,false); got != 5 { t.Errorf("single item costs %d, want 5", got) }
    if got := Fee(10,false,true,true); got != 5 { t.Errorf("ten items by remote express cost %d, want 5", got) }
    if got := Fee(4,true,false,false); got != 0 { t.Errorf("member order costs %d, want 0", got) }
}
