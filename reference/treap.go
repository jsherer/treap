/*
   immutable treaps
   - for fast set operations on immutable treaps, see:
     http://www.cs.cmu.edu/~scandal/papers/treaps-spaa98.pdf

   ---

   Copyright (C) 2012 Steve Yen
   Copyright (C) 2014 Jordan Sherer <jordan@widefido.com>

   Permission is hereby granted, free of charge, to any person obtaining
   a copy of this software and associated documentation files (the
   "Software"), to deal in the Software without restriction, including
   without limitation the rights to use, copy, modify, merge, publish,
   distribute, sublicense, and/or sell copies of the Software, and to
   permit persons to whom the Software is furnished to do so, subject to
   the following conditions:

   The above copyright notice and this permission notice shall be
   included in all copies or substantial portions of the Software.

   THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
   EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
   MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
   NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE
   LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
   OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
   WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
*/
package treap

import (
	"math/rand"
)

// Item container
type Item struct {
	Key
	Value
}

// Comparator returns an integer comparing the two items
// lexicographically. The result will be 0 if a==b, -1 if a < b, and
// +1 if a > b.
type Comparator func(a, b *Item) int

// Allocator returns a new node pointer
type Allocator func() *Node

///////////
// Treap //
///////////

type Treap struct {
	compare Comparator
	alloc   Allocator
	root    *Node
}

// Create a new treap with the provided comparator and allocator functions
func New() *Treap {
	return NewWithAlloc(ItemComparator, DefaultNodeAlloc)
}

// Create a new treap with the provided comparator and allocator functions
func NewWithAlloc(c Comparator, a Allocator) *Treap {
	return &Treap{
		compare: c,
		alloc:   a,
		root:    nil,
	}
}

// Return the root node
func (t *Treap) Root() *Node {
	return t.root
}

// Return the smallest item from the treap, if one exists
func (t *Treap) Min() *Item {
	n := t.root
	if n == nil {
		return nil
	}

	for n.left != nil {
		n = n.left
	}
	return n.item
}

// Return the largest item from the treap, if one exists
func (t *Treap) Max() *Item {
	n := t.root
	if n == nil {
		return nil
	}

	for n.right != nil {
		n = n.right
	}
	return n.item
}

// Union two treaps to create a new treap
func (t *Treap) Union(v *Treap) *Treap {
	return &Treap{
		compare: t.compare,
		alloc:   t.alloc,
		root:    t.union(t.root, v.root),
	}
}

// Intersect two treaps to create a new treap
func (t *Treap) Intersect(v *Treap) *Treap {
	return &Treap{
		compare: t.compare,
		alloc:   t.alloc,
		root:    t.intersect(t.root, v.root),
	}
}

// Subtract two treaps to create a new treap
func (t *Treap) Subtract(v *Treap) *Treap {
	return &Treap{
		compare: t.compare,
		alloc:   t.alloc,
		root:    t.diff(t.root, v.root, true),
	}
}

// Get an item from the treap, if it exists
func (t *Treap) Get(target *Item) *Item {
	n := t.root
	for n != nil {
		c := t.compare(target, n.item)
		if c < 0 {
			n = n.left
		} else if c > 0 {
			n = n.right
		} else {
			return n.item
		}
	}
	return nil
}

// Replace the item (if it already exists in the treap) with this new item
// by checking for the existing item (when the compare function returns 0).
//
// The replacement into works by spliting the treap at the item, then ignoring
// the existing item, then unioning the left and right treaps with the new
// item to be inserted into the treap.
func (t *Treap) Upsert(item *Item, priority int) *Treap {
	// split the treap (ignoring the existing item)
	left, _, right := t.split(t.root, item)

	// union the two treaps
	r := t.union(left, right)

	// then union the new node into the treap
	r = t.union(r, t.alloc().Init(
		item,
		priority,
		nil,
		nil,
	))

	return &Treap{
		compare: t.compare,
		alloc:   t.alloc,
		root:    r,
	}
}

// Upsert with a random priority
func (t *Treap) UpsertRandom(item *Item) *Treap {
	return t.Upsert(item, rand.Int())
}

// Delete an item from the treap if it exists
func (t *Treap) Delete(target *Item) *Treap {
	left, _, right := t.split(t.root, target)
	return &Treap{
		compare: t.compare,
		alloc:   t.alloc,
		root:    t.join(left, right),
	}
}

// Return a copy of the current treap
func (t *Treap) Copy() *Treap {
	return &Treap{
		compare: t.compare,
		alloc:   t.alloc,
		root:    t.root,
	}
}

/////////////
// Visitor //
/////////////

type ItemVisitor func(i *Item) bool

// Visit items greater-than-or-equal to the pivot.
func (t *Treap) VisitAscend(pivot *Item, visitor ItemVisitor) {
	t.visitAscend(t.root, pivot, visitor)
}

func (t *Treap) visitAscend(n *Node, pivot *Item, visitor ItemVisitor) bool {
	if n == nil {
		return true
	}
	if t.compare(pivot, n.item) <= 0 {
		if !t.visitAscend(n.left, pivot, visitor) {
			return false
		}
		if !visitor(n.item) {
			return false
		}
	}
	return t.visitAscend(n.right, pivot, visitor)
}

// Intersect two treaps into one rooted at the highest priority
func (t *Treap) intersect(this *Node, that *Node) *Node {
	if this == nil || that == nil {
		return nil
	}

	if this.priority < that.priority {
		this, that = that, this
	}

	left, middle, right := t.split(that, this.item)

	l := t.intersect(this.left, left)
	r := t.intersect(this.right, right)

	if middle == nil {
		return t.join(l, r)
	} else {
		return t.alloc().Init(
			this.item,
			this.priority,
			l,
			r,
		)
	}
}

// Subtract two treaps into one rooted at the highest priority
func (t *Treap) diff(this *Node, that *Node, subtractThat bool) *Node {
	if this == nil || that == nil {
		if subtractThat {
			return this
		} else {
			return that
		}
	}

	if this.priority < that.priority {
		subtractThat = !subtractThat
		this, that = that, this
	}

	left, middle, right := t.split(that, this.item)

	l := t.diff(this.left, left, subtractThat)
	r := t.diff(this.right, right, subtractThat)

	// keep this if no dup and subtract that
	if middle == nil && subtractThat {
		return t.alloc().Init(
			this.item,
			this.priority,
			l,
			r,
		)
	} else {
		return t.join(l, r)
	}
}

// Union two treaps into one rooted at the highest priority
func (t *Treap) union(this *Node, that *Node) *Node {
	if this == nil {
		return that
	}

	if that == nil {
		return this
	}

	if this.priority < that.priority {
		this, that = that, this
	}

	left, _, right := t.split(that, this.item)

	return t.alloc().Init(
		this.item,
		this.priority,
		t.union(this.left, left),
		t.union(this.right, right),
	)
}

// Splits a treap into two treaps based on a split item "s".
// The result tuple-3 means (left, X, right), where X is either...
// nil - meaning the item s was not in the original treap.
// non-null - returning the node that had item s.
// The tuple-3's left result has items < s,
// and the tuple-3's right result has items > s.
func (t *Treap) split(n *Node, s *Item) (*Node, *Node, *Node) {
	if n == nil {
		return nil, nil, nil
	}

	c := t.compare(n.item, s)
	if c < 0 {
		left, middle, right := t.split(n.right, s)

		return t.alloc().Init(
			n.item,
			n.priority,
			n.left,
			left,
		), middle, right

	} else if c > 0 {
		left, middle, right := t.split(n.left, s)

		return left, middle, t.alloc().Init(
			n.item,
			n.priority,
			right,
			n.right,
		)
	} else {
		return n.left, n, n.right
	}
}

// Like union, but assumes all the items from this are < items from that.
func (t *Treap) join(this *Node, that *Node) *Node {
	if this == nil {
		return that
	}

	if that == nil {
		return this
	}

	if this.priority < that.priority {
		return t.alloc().Init(
			this.item,
			this.priority,
			this.left,
			t.join(this.right, that),
		)
	} else {
		return t.alloc().Init(
			that.item,
			that.priority,
			t.join(this, that.left),
			that.right,
		)
	}
}

//////////////
// Iterator //
//////////////

type Iterator struct {
	t     *Treap
	stack *NodeStack
	skips *NodeStack // used to skip parent nodes that are < the request key while seeking
}

// Create a new iterator
func (t *Treap) Iterator() *Iterator {
	return &Iterator{
		t:     t,
		stack: NewNodeStack(),
		skips: NewNodeStack(),
	}
}

// Seek to the first item in the treap
func (i *Iterator) First() bool {
	current := i.t.root

	i.stack.Clear()
	i.skips.Clear()

	for current != nil {
		i.stack.Push(current)
		current = current.left
	}

	return i.stack.Peek() != nil
}

// Seek to the last item in the treap
func (i *Iterator) Last() bool {
	current := i.t.root

	i.stack.Clear()
	i.skips.Clear()

	for current != nil {
		i.stack.Push(current)
		current = current.right
	}

	return i.stack.Peek() != nil
}

// Seek to the target item, or the next largest item if the target does not exist
func (i *Iterator) Seek(target *Item) bool {
	i.stack.Clear()
	i.skips.Clear()

	current := i.t.root

	for current != nil {
		c := i.t.compare(target, current.item)
		if c < 0 {
			i.stack.Push(current)
			current = current.left
		} else if c > 0 {
			i.stack.Push(current)
			// because we want the treap to return the "next greatest" key
			// while seeking, not just the "closest" key, we maintain a stack
			// of nodes to skip if we do not find the key.
			i.skips.Push(current)
			current = current.right
		} else {
			i.stack.Push(current)
			return true
		}
	}

	// if we have skips and have nodes on the stack, pop the nodes on the
	// stack for every skip that matches so we eventually return either the
	// "next greatest" key or nil if there is no "next greatest" key.
	for i.skips.Peek() != nil && i.stack.Peek() != nil {
		if i.skips.Peek() != i.stack.Peek() {
			break
		}
		i.skips.Pop()
		i.stack.Pop()
	}

	return i.stack.Peek() != nil
}

func (i *Iterator) Prev() bool {
	node := i.stack.Peek()
	if node == nil {
		return false
	}

	if node.left == nil {
		tn := i.stack.Pop()
		for {
			peek := i.stack.Peek()
			if peek == nil || peek.left != tn {
				break
			}
			tn = i.stack.Pop()
		}
	} else {
		tn := node.left
		for tn != nil {
			i.stack.Push(tn)
			tn = tn.right
		}
	}

	return i.stack.Peek() != nil
}

func (i *Iterator) Next() bool {
	node := i.stack.Peek()
	if node == nil {
		return false
	}

	if node.right == nil {
		tn := i.stack.Pop()
		for {
			peek := i.stack.Peek()
			if peek == nil || peek.right != tn {
				break
			}
			tn = i.stack.Pop()
		}
	} else {
		tn := node.right
		for tn != nil {
			i.stack.Push(tn)
			tn = tn.left
		}
	}

	return i.stack.Peek() != nil
}

// Return whether or not the cursor is pointing to a valid location
func (i *Iterator) Valid() bool {
	return i.stack.Peek() != nil
}

// Return the current item, if one exists
func (i *Iterator) Current() *Item {
	current := i.stack.Peek()
	if current == nil {
		return nil
	}
	return current.item
}

//////////
// Node //
//////////

type Node struct {
	item     *Item
	priority int
	left     *Node
	right    *Node
}

func (n *Node) Init(item *Item, priority int, left *Node, right *Node) *Node {
	n.item = item
	n.priority = priority
	n.left = left
	n.right = right
	return n
}

// Return the item
func (n *Node) Item() *Item {
	return n.item
}

// Return the priority
func (n *Node) Priority() int {
	return n.priority
}

// Return the left child node
func (n *Node) Left() *Node {
	return n.left
}

// Return the right child node
func (n *Node) Right() *Node {
	return n.right
}

///////////////
// NodeStack //
///////////////

type NodeStack struct {
	stack []*Node
	size  int
}

func NewNodeStack() *NodeStack {
	return &NodeStack{
		stack: make([]*Node, 0),
		size:  0,
	}
}

func (self *NodeStack) Clear() {
	self.stack = make([]*Node, 0)
	self.size = 0
}

func (self *NodeStack) Push(node *Node) {
	self.stack = append(self.stack, node)
	self.size++
}

func (self *NodeStack) Pop() *Node {
	if self.size <= 0 {
		return nil
	}
	front := self.stack[self.size-1]
	self.stack = self.stack[:self.size-1]
	self.size--
	return front
}

func (self *NodeStack) Peek() *Node {
	if self.size <= 0 {
		return nil
	}
	return self.stack[self.size-1]
}

func DefaultNodeAlloc() *Node {
	return &Node{}
}

////////////////////
// Slab Allocator //
////////////////////

const SlabSize = 1024

type Slab struct {
	nodes    [SlabSize]SlabNode
	freelist *SlabNode
}

type SlabNode struct {
	Node
	next *SlabNode
}

func NewSlab() *Slab {
	s := &Slab{}
	s.freelist = &s.nodes[0]

	prev := s.freelist
	for i := 1; i < len(s.nodes); i++ {
		curr := &s.nodes[i]
		prev.next = curr
		prev = curr
	}

	return s
}

func (self *Slab) Alloc() *SlabNode {
	n := self.freelist
	if n == nil {
		return &SlabNode{}
	}

	self.freelist = n.next
	n.next = n
	return n
}

func (self *Slab) Free(n *SlabNode) {
	if n.next == n {
		n.next = self.freelist
		self.freelist = n
	}
}

/*
// TODO: we were using this for iterating through the treap with parent pointers
func (i *Iterator) Prev() bool {
	// 1) If left subtree of node is not NULL, then pred lies in left subtree.
	//    Go to left subtree and return the node with minimum key value in left subtree.
	// 2) If left subtree of node is NULL, then pred is one of the ancestors. Do following.
	//    Travel up using the parent pointer until you see a node which is right child of itâ€™s parent. The parent of such a node is the pred.

	if i.current == nil {
		return false
	}

	// 1)
	if i.current.left != nil {
		c := i.current.left
		for c.right != nil {
			c = c.right
		}
		i.current = c
		return c != nil
	}

	// 2)
	n := i.current
	p := n.parent
	for p != nil && n == p.left {
		n = p
		p = p.parent
	}

	i.current = p
	return p != nil
}

func (i *Iterator) Next() bool {
	// 1) If right subtree of node is not NULL, then succ lies in right subtree.
	//    Go to right subtree and return the node with minimum key value in right subtree.
	// 2) If right sbtree of node is NULL, then succ is one of the ancestors. Do following.
	//    Travel up using the parent pointer until you see a node which is left child of itâ€™s parent. The parent of such a node is the succ.

	if i.current == nil {
		return false
	}

	// 1)
	if i.current.right != nil {
		c := i.current.right
		for c.left != nil {
			c = c.left
		}
		i.current = c
		return c != nil
	}

	// 2)
	n := i.current
	p := n.parent
	for p != nil && n == p.right {
		n = p
		p = p.parent
	}

	i.current = p
	return p != nil
}
*/
