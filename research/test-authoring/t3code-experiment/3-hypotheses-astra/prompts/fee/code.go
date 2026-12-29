package shipping

// Fee returns the shipping price in credits.
func Fee(items int, member, express, remote bool) int {
    if items == 0 {
        return 0
    }
    price := 5
    if member || items >= 10 {
        price = 0
    }
    if express {
        price += 3
    }
    if remote {
        price += 2
    }
    return price
}
