package treap

import (
	"bytes"
	"encoding/binary"
	"fmt"
	"math/rand"
	"sync"
	"testing"
)

func TestTreap(t *testing.T) {
	x := New()
	if x == nil {
		t.Errorf("expected new treap")
	}

	tests := []struct {
		op  string
		val string
		pri int
		exp string
	}{
		{"get", "not-there", -1, "NIL"},
		{"ups", "a", 100, ""},
		{"get", "a", -1, "a"},
		{"ups", "b", 200, ""},
		{"get", "a", -1, "a"},
		{"get", "b", -1, "b"},
		{"ups", "c", 300, ""},
		{"get", "a", -1, "a"},
		{"get", "b", -1, "b"},
		{"get", "c", -1, "c"},
		{"get", "not-there", -1, "NIL"},
		{"ups", "a", 400, ""},
		{"get", "a", -1, "a"},
		{"get", "b", -1, "b"},
		{"get", "c", -1, "c"},
		{"get", "not-there", -1, "NIL"},
		{"del", "a", -1, ""},
		{"get", "a", -1, "NIL"},
		{"get", "b", -1, "b"},
		{"get", "c", -1, "c"},
		{"get", "not-there", -1, "NIL"},
		{"ups", "a", 10, ""},
		{"get", "a", -1, "a"},
		{"get", "b", -1, "b"},
		{"get", "c", -1, "c"},
		{"get", "not-there", -1, "NIL"},
		{"del", "a", -1, ""},
		{"del", "b", -1, ""},
		{"del", "c", -1, ""},
		{"get", "a", -1, "NIL"},
		{"get", "b", -1, "NIL"},
		{"get", "c", -1, "NIL"},
		{"get", "not-there", -1, "NIL"},
		{"del", "a", -1, ""},
		{"del", "b", -1, ""},
		{"del", "c", -1, ""},
		{"get", "a", -1, "NIL"},
		{"get", "b", -1, "NIL"},
		{"get", "c", -1, "NIL"},
		{"get", "not-there", -1, "NIL"},
		{"ups", "a", 10, ""},
		{"get", "a", -1, "a"},
		{"get", "b", -1, "NIL"},
		{"get", "c", -1, "NIL"},
		{"get", "not-there", -1, "NIL"},
	}

	for testIdx, test := range tests {
		switch test.op {
		case "get":
			i := x.Get(&Item{Key: []byte(test.val)})
			if (i == nil || i.Value == nil) && test.exp != "NIL" {
				t.Errorf("test: %v, on Get, expected: %v, got: %v", testIdx, test.exp, i)
			}

			if i != nil && i.Value != nil && string(i.Value) != test.exp {
				t.Errorf("test: %v, on Get, expected: %v, got: %v", testIdx, test.exp, i)
			}

		case "ups":
			var value []byte
			if test.exp == "NIL" {
				value = nil
			} else {
				value = []byte(test.val)
			}
			x = x.Upsert(&Item{Key: []byte(test.val), Value: value}, test.pri)

		case "del":
			x = x.Delete(&Item{Key: []byte(test.val)})
		}
	}
}

func load(x *Treap, arr []string) *Treap {
	for i, s := range arr {
		x = x.Upsert(&Item{Key: []byte(s)}, i)
	}
	return x
}

func visitExpect(t *testing.T, x *Treap, start string, arr []string) {
	n := 0
	x.VisitAscend(&Item{Key: []byte(start)}, func(i *Item) bool {
		if string(i.Key) != arr[n] {
			t.Errorf("expected visit item: %v, saw: %v", arr[n], i)
		}
		n++
		return true
	})
	if n != len(arr) {
		t.Errorf("expected # visit callbacks: %v, saw: %v", len(arr), n)
	}
}

func TestVisit(t *testing.T) {
	x := New()
	visitExpect(t, x, "a", []string{})

	x = load(x, []string{"e", "d", "c", "c", "a", "b", "a"})

	visitX := func() {
		visitExpect(t, x, "a", []string{"a", "b", "c", "d", "e"})
		visitExpect(t, x, "a1", []string{"b", "c", "d", "e"})
		visitExpect(t, x, "b", []string{"b", "c", "d", "e"})
		visitExpect(t, x, "b1", []string{"c", "d", "e"})
		visitExpect(t, x, "c", []string{"c", "d", "e"})
		visitExpect(t, x, "c1", []string{"d", "e"})
		visitExpect(t, x, "d", []string{"d", "e"})
		visitExpect(t, x, "d1", []string{"e"})
		visitExpect(t, x, "e", []string{"e"})
		visitExpect(t, x, "f", []string{})
	}
	visitX()

	var y *Treap
	y = x.Upsert(&Item{Key: []byte("f")}, 1)
	y = y.Delete(&Item{Key: []byte("a")})
	y = y.Upsert(&Item{Key: []byte("cc")}, 2)
	y = y.Delete(&Item{Key: []byte("c")})

	visitExpect(t, y, "a", []string{"b", "cc", "d", "e", "f"})
	visitExpect(t, y, "a1", []string{"b", "cc", "d", "e", "f"})
	visitExpect(t, y, "b", []string{"b", "cc", "d", "e", "f"})
	visitExpect(t, y, "b1", []string{"cc", "d", "e", "f"})
	visitExpect(t, y, "c", []string{"cc", "d", "e", "f"})
	visitExpect(t, y, "c1", []string{"cc", "d", "e", "f"})
	visitExpect(t, y, "d", []string{"d", "e", "f"})
	visitExpect(t, y, "d1", []string{"e", "f"})
	visitExpect(t, y, "e", []string{"e", "f"})
	visitExpect(t, y, "f", []string{"f"})
	visitExpect(t, y, "z", []string{})

	// The x treap should be unchanged.
	visitX()

	if string(x.Min().Key) != "a" {
		t.Errorf("expected min of a")
	}
	if string(x.Max().Key) != "e" {
		t.Errorf("expected max of d")
	}
	if string(y.Min().Key) != "b" {
		t.Errorf("expected min of b")
	}
	if string(y.Max().Key) != "f" {
		t.Errorf("expected max of f")
	}
}

func TestHeap(t *testing.T) {
	count := 100000

	tree := New()

	for i := 0; i < count; i++ {
		buf := make([]byte, 8)
		binary.BigEndian.PutUint64(buf, uint64(i))
		tree = tree.UpsertRandom(&Item{Key: buf})
	}

	for i := 0; i < count; i += 2 {
		buf := make([]byte, 8)
		binary.BigEndian.PutUint64(buf, uint64(-i))
		tree = tree.UpsertRandom(&Item{Key: buf})
	}

	root := tree.Root()

	testHeapProperty(t, root, root.priority)
}

func testHeapProperty(t *testing.T, node *Node, parentPriority int) {
	if node.priority > parentPriority {
		t.Errorf("node.priority = %d, want <= %d", node.priority, parentPriority)
	}
	if node.left != nil {
		testHeapProperty(t, node.left, node.priority)
	}
	if node.right != nil {
		testHeapProperty(t, node.right, node.priority)
	}
}

func TestImmediateConsistency(t *testing.T) {
	count := 100000

	tree := New()
	for i := 0; i < count; i++ {
		buf := make([]byte, 8)
		binary.BigEndian.PutUint64(buf, uint64(i))

		buf2 := make([]byte, 8)
		binary.BigEndian.PutUint64(buf2, uint64(i))
		tree = tree.UpsertRandom(&Item{Key: buf, Value: buf2})

		item := tree.Get(&Item{Key: buf})
		if bytes.Compare(item.Value, buf2) != 0 {
			t.Fatalf("expected v = %v, got %v", buf2, item.Value)
		}
	}
}

func TestDelayedConsistency(t *testing.T) {
	count := 100000

	tree := New()
	for i := 0; i < count; i++ {
		buf := make([]byte, 8)
		binary.BigEndian.PutUint64(buf, uint64(i))

		buf2 := make([]byte, 8)
		binary.BigEndian.PutUint64(buf2, uint64(i))
		tree = tree.UpsertRandom(&Item{Key: buf, Value: buf2})
	}

	for i := 0; i < count; i++ {
		buf := make([]byte, 8)
		binary.BigEndian.PutUint64(buf, uint64(i))
		item := tree.Get(&Item{Key: buf})
		if bytes.Compare(item.Value, buf) != 0 {
			t.Fatalf("expected v = %v, got %v", buf, item.Value)
		}
	}
}

func TestUpsert(t *testing.T) {
	tree := New()

	t2 := tree.UpsertRandom(&Item{Key: []byte("a"), Value: []byte("a")})
	item2 := t2.Get(&Item{Key: []byte("a")})
	if bytes.Compare(item2.Value, []byte("a")) != 0 {
		t.Fatalf("expected v = %v, got %v", []byte("a"), item2.Value)
	}
	t3 := t2.UpsertRandom(&Item{Key: []byte("a"), Value: []byte("b")})
	item3 := t3.Get(&Item{Key: []byte("a")})
	if bytes.Compare(item3.Value, []byte("b")) != 0 {
		t.Fatalf("expected v = %v, got %v", []byte("b"), item3.Value)
	}
	t4 := t3.UpsertRandom(&Item{Key: []byte("a"), Value: []byte("c")})
	item4 := t4.Get(&Item{Key: []byte("a")})
	if bytes.Compare(item4.Value, []byte("c")) != 0 {
		t.Fatalf("expected v = %v, got %v", []byte("c"), item4.Value)
	}
}

func TestUpsertConsistency(t *testing.T) {
	count := 100000

	key := []byte("test")

	tree := New()
	for i := 0; i < count; i++ {
		buf2 := make([]byte, 8)
		binary.BigEndian.PutUint64(buf2, uint64(i))
		//tree = tree.Delete(KV{k: key})
		tree = tree.UpsertRandom(&Item{Key: key, Value: buf2})
		item := tree.Get(&Item{Key: key})
		if bytes.Compare(item.Value, buf2) != 0 {
			t.Fatalf("expected v = %v, got %v", buf2, item.Value)
		}
	}

	buf2 := make([]byte, 8)
	binary.BigEndian.PutUint64(buf2, uint64(count-1))
	item := tree.Get(&Item{Key: key})
	if bytes.Compare(item.Value, buf2) != 0 {
		t.Fatalf("expected v = %v, got %v", buf2, item.Value)
	}
}

func TestIterator(t *testing.T) {
	x := New()

	count := 1000000

	for i := 0; i < count; i++ {
		buf := make([]byte, 8)
		binary.BigEndian.PutUint64(buf, uint64(i))
		x = x.UpsertRandom(&Item{Key: buf})
	}

	i := 0
	iter := x.Iterator()

	iter.First()
	if !iter.Valid() {
		t.Errorf("expected first to be valid")
	}

	first := binary.BigEndian.Uint64(iter.Current().Key)
	if first != 0 {
		t.Errorf("expected first to be 0, got %v", first)
	}

	iter.Last()
	last := binary.BigEndian.Uint64(iter.Current().Key)
	if last != uint64(count-1) {
		t.Errorf("expected first to be %v, got %v", count-1, last)
	}

	iter.First()
	first = binary.BigEndian.Uint64(iter.Current().Key)
	if first != 0 {
		t.Errorf("expected first to be 0, got %v", first)
	}

	iter.Seek(&Item{Key: []byte("\x00")})
	if iter.Current() == nil {
		t.Fatalf("expected seek '\x00' to not be nil")
	}
	value := binary.BigEndian.Uint64(iter.Current().Key)
	if value != 0 {
		t.Errorf("expected value to be 0, got %v", value)
	}

	iter.Seek(&Item{Key: []byte("a")})
	if iter.Current() != nil {
		t.Errorf("expected seek 'a' to be nil, got %v", iter.Current())
	}

	i = 0
	for iter.First(); iter.Valid(); iter.Next() {
		j := binary.BigEndian.Uint64(iter.Current().Key)
		if uint64(i) != j {
			t.Errorf("expected i=%v, got j=%v", i, j)
		}

		i++
	}

	if i != count {
		t.Errorf("expected count=%v, got %v", count, i)
	}

	i = count - 1
	for iter.Last(); iter.Valid(); iter.Prev() {
		j := binary.BigEndian.Uint64(iter.Current().Key)
		if uint64(i) != j {
			t.Errorf("expected i=%v, got j=%v", i, j)
		}

		i--
	}

	if i != -1 {
		t.Errorf("expected count=%v, got %v", count, i)
	}

	i = count / 2
	buf := make([]byte, 8)
	binary.BigEndian.PutUint64(buf, uint64(i))
	for iter.Seek(&Item{Key: buf}); iter.Valid(); iter.Next() {
		j := binary.BigEndian.Uint64(iter.Current().Key)
		if uint64(i) != j {
			t.Errorf("expected i=%v, got j=%v", i, j)
		}

		i++
	}

	if i != count {
		t.Errorf("expected count=%v, got %v", count, i)
	}
}

func TestUnion(t *testing.T) {
	count := 1000

	a := New()
	b := New()
	c := New()
	for i := 0; i < count/2; i++ {
		buf := make([]byte, 8)
		binary.BigEndian.PutUint64(buf, uint64(i+1))
		a = a.UpsertRandom(&Item{Key: buf})
	}
	for i := 0; i < count; i++ {
		buf := make([]byte, 8)
		binary.BigEndian.PutUint64(buf, uint64(i))
		b = b.UpsertRandom(&Item{Key: buf})
	}
	for i := 0; i < count/2; i++ {
		buf := make([]byte, 8)
		binary.BigEndian.PutUint64(buf, uint64(i+2))
		c = c.UpsertRandom(&Item{Key: buf})
	}

	d := a.Union(b).Union(c)

	iter := d.Iterator()

	iter.First()
	if !iter.Valid() {
		t.Errorf("expected first to be valid")
	}

	first := binary.BigEndian.Uint64(iter.Current().Key)
	if first != 0 {
		t.Errorf("expected first to be 0, got %v", first)
	}

	iter.Last()
	if !iter.Valid() {
		t.Errorf("expected last to be valid")
	}

	last := binary.BigEndian.Uint64(iter.Current().Key)
	if last != uint64(count-1) {
		t.Errorf("expected last to be %v, got %v", count-1, last)
	}

	i := 0
	for iter.First(); iter.Valid(); iter.Next() {
		val := binary.BigEndian.Uint64(iter.Current().Key)
		if val != uint64(i) {
			t.Errorf("expected to be %v, got %v", i, val)
		}

		i++
	}

	if i != count {
		t.Errorf("expected count to be %v, got %v", count, i)
	}
}

func TestIntersect(t *testing.T) {
	count := 1000

	a := New()
	b := New()
	for i := 0; i < count/2; i++ {
		buf := make([]byte, 8)
		binary.BigEndian.PutUint64(buf, uint64(i))
		a = a.UpsertRandom(&Item{Key: buf})
	}
	for i := 0; i < count; i += 2 {
		buf := make([]byte, 8)
		binary.BigEndian.PutUint64(buf, uint64(i))
		b = b.UpsertRandom(&Item{Key: buf})
	}

	c := a.Intersect(b)

	iter := c.Iterator()

	iter.First()
	if !iter.Valid() {
		t.Errorf("expected first to be valid")
	}

	first := binary.BigEndian.Uint64(iter.Current().Key)
	if first != 0 {
		t.Errorf("expected first to be 0, got %v", first)
	}

	iter.Last()
	if !iter.Valid() {
		t.Errorf("expected last to be valid")
	}

	last := binary.BigEndian.Uint64(iter.Current().Key)
	if last != uint64(count/2)-2 {
		t.Errorf("expected last to be %v, got %v", count/2-2, last)
	}

	i := 0
	for iter.First(); iter.Valid(); iter.Next() {
		i++
	}

	if i != count/2/2 {
		t.Errorf("expected count to be %v, got %v", count/2/2, i)
	}
}

func TestDifference(t *testing.T) {
	count := 1000

	a := New()
	b := New()
	for i := 0; i < count/2; i++ {
		buf := make([]byte, 8)
		binary.BigEndian.PutUint64(buf, uint64(i))
		a = a.UpsertRandom(&Item{Key: buf})
	}
	for i := 0; i < count; i += 2 {
		buf := make([]byte, 8)
		binary.BigEndian.PutUint64(buf, uint64(i))
		b = b.UpsertRandom(&Item{Key: buf})
	}

	c := a.Subtract(b)

	iter := c.Iterator()

	iter.First()
	if !iter.Valid() {
		t.Errorf("expected first to be valid")
	}

	first := binary.BigEndian.Uint64(iter.Current().Key)
	if first != 1 {
		t.Errorf("expected first to be 1, got %v", first)
	}

	iter.Last()
	if !iter.Valid() {
		t.Errorf("expected last to be valid")
	}

	last := binary.BigEndian.Uint64(iter.Current().Key)
	if last != uint64(count/2)-1 {
		t.Errorf("expected last to be %v, got %v", count/2-1, last)
	}

	i := 0
	for iter.First(); iter.Valid(); iter.Next() {
		i++
	}

	if i != count/2/2 {
		t.Errorf("expected count to be %v, got %v", count/2/2, i)
	}
}

func TestSnapshotMutation(t *testing.T) {
	count := 1000

	tree := New()

	for i := 0; i < count; i++ {
		buf := make([]byte, 8)
		binary.BigEndian.PutUint64(buf, uint64(i))
		tree = tree.UpsertRandom(&Item{Key: buf, Value: buf})
	}

	u := tree.Copy()

	for i := 0; i < count; i += 2 {
		buf := make([]byte, 8)
		binary.BigEndian.PutUint64(buf, uint64(i))
		u = u.Delete(&Item{Key: buf})
	}

	j := 1
	iter := tree.Iterator()
	iter.First()
	for iter.Next() {
		j++
	}

	if j != count {
		t.Fatalf("j = %d, want %d", j, count)
	}
}

func TestConcurrency(t *testing.T) {
	lck := &sync.Mutex{}
	tree := New()

	total := 100000
	keyspace := 100000
	jobs := 10

	written := make(map[string]bool, 0)

	var wg sync.WaitGroup
	for i := 0; i < jobs; i++ {
		wg.Add(1)
		go func() {
			for j := 0; j < total/jobs; j++ {
				lck.Lock()
				vs := fmt.Sprintf("%012d", rand.Intn(keyspace))
				v := []byte(vs)
				tree = tree.UpsertRandom(&Item{Key: v, Value: v})
				written[vs] = true
				lck.Unlock()
			}
			wg.Done()
		}()
	}

	wg.Wait()

	totalWritten := len(written)

	iter := tree.Iterator()
	count := 0
	for iter.First(); iter.Valid(); iter.Next() {
		kv := iter.Current()
		if _, ok := written[string(kv.Key)]; !ok {
			t.Fatalf("%s found but not written", string(kv.Key))
		}

		count++
	}

	if count != totalWritten {
		t.Fatalf("%d found, %d written", count, totalWritten)
	}
}

func BenchmarkTreapUpsert(b *testing.B) {
	t := New()
	b.ResetTimer()
	for i := 0; i < b.N; i++ {
		buf := make([]byte, 8)
		binary.BigEndian.PutUint64(buf, uint64(i))
		t = t.UpsertRandom(&Item{Key: buf})
	}
}

func BenchmarkTreapIterateNext(b *testing.B) {
	count := 1000000

	t := New()

	for i := 0; i < count; i++ {
		buf := make([]byte, 8)
		binary.BigEndian.PutUint64(buf, uint64(i))
		t = t.UpsertRandom(&Item{Key: buf})
	}

	b.ResetTimer()

	iter := t.Iterator()
	iter.First()
	for i := 0; i < b.N; i++ {
		if !iter.Next() {
			break
		}
	}
}
