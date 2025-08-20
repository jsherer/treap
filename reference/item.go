/*
   Item type to use for the treap
*/
package treap

import (
	"bytes"
)

// Key type
type Key []byte

// Value type
type Value []byte

// Default item compare
func ItemComparator(a, b *Item) int {
	return bytes.Compare(a.Key, b.Key)
}
