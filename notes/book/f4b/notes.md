# Ultimate Rust Foundations, Module 4 "Memory", lessons 4.6-4.9: discussion notes (Book 11)

Student's word 2026-12-09 ("Start book 11"). Plan: `notes/book/f4_plan.md`. Captured 2026-12-09 from the Ardan
player at 1.75x, audio only (raw transcripts in the gitignored `ardan/capture/2.4.7`-`2.4.10`). Every point of each
video, in my own words, for discussion. Every output quoted is a real run on this PC (`code/ws_run.py`, Rust 1.96,
edition 2024, no crates). "(note: ...)" marks something I checked on today's Rust that the video does not say, or says
differently.

## 2.4.7 4.6 Traits (25:07)
- Traits have been used a lot and mentioned briefly, never explained. Coming from another language: a trait is an
  interface. A promise: if my type implements this trait, it offers these functions, and (Rust cannot check this)
  they do what the trait says.
- `#[derive(Debug)]` writes code for you. He shows that code written out for `struct Point { x, y }`:
  `impl fmt::Debug for Point { fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result { f.debug_struct("Point")
  .field("x", &self.x).field("y", &self.y).finish() } }`. `debug_struct` is a helper that also handles pretty-print
  layout; `f` is a formatter you keep writing into (usually the screen, maybe somewhere else). The derive saves you
  writing and naming every field yourself. Real run (`tr_debug.out`): `Point { x: 1, y: 2 }` and the `{:#?}` form on
  four lines.
- Debug is an interface: every debug-printable type implements it, by derive or by hand. All traits work that way: a
  promise that a type can do something.
- Your own trait: `trait Animal { fn speak(&self); }`, private by default or `pub`. Say `&self` if the function needs
  the data. Empty `struct Cat;` (no data, it just exists), `impl Animal for Cat { fn speak(&self) { println!("Meow") } }`.
  You cannot implement a trait and leave out its functions (unless the trait gives a default; later).
  (note, real run `tr_missing.out`: `error[E0046]: not all trait items implemented, missing: speak`.)
- `let cat = Cat; cat.speak();` works although Cat itself has no speak method: it keeps the Animal promise. A Dog says
  Woof. "So far you probably think you are reading the Java tutorial."
- Traits as parameters: `fn speak_twice(animal: &impl Animal)`: you do not know if it is a cat or a dog, only the
  Animal functions are visible, nothing cat- or dog-specific. "Sounds like my 18-month-old daughter: meow, woof, meow,
  meow." (note, real run `tr_cat_only.out`: calling a Cat-only method there: `error[E0599]: no method named purr found
  for reference &impl Animal`.)
- Required traits: `trait Animal: Debug` = to be an Animal you must also be debug-printable. Then every impl without
  Debug is refused (real run `tr_no_debug.out`: `error[E0277]: Cat doesn't implement Debug`, note: add
  `#[derive(Debug)]`); with the derive it works, and `speak_twice` can print `{animal:?}` because Rust knows every
  Animal is Debug. Small categories of functionality, combined.
- Traits as return types (seen in Axum): `fn make_animal() -> impl Animal { Cat }`. The caller only knows it is "some
  Animal", can call the Animal functions, has no easy way to the concrete type, and mostly does not need it.
  Real run (`tr_animals.out`): Meow, Woof, Meow, Meow, `Cat`, Meow, then the Vec below: Meow, Woof.
- Cats and dogs in one Vec. `let animals: Vec<impl Animal> = vec![Cat, Dog]`: "impl Trait is only allowed in
  function and inherent method return types, not in variable bindings" ("not a particularly helpful message").
  (note, real run `tr_impl_let.out`: `error[E0562]: impl Trait is not allowed in the type of variable bindings`, note:
  only in arguments and return types of functions and methods.) `Vec<dyn Animal>`: "the size for values of type
  dyn Animal cannot be known at compilation time" (real run `tr_dyn_no_box.out`, E0277, help: Sized is not implemented).
- Why: a Vec stores its items next to each other and must know exactly how big each one is. A trait has no size: a
  cat, a dog or an elephant may come in. So each animal goes in a Box (a smart pointer: a fixed-size pointer to space
  on the heap): `Vec<Box<dyn Animal>>`. Same as the Box<dyn Error> earlier: an io error and another error are
  different sizes. `dyn` = look at run time: a cat goes in, a cat-sized box; an elephant, an elephant-sized box.
- That fixes the left side, not the right: each item must be wrapped, `vec![Box::new(Cat), Box::new(Dog)]`.
  (note, real run `tr_box_no_wrap.out`: `error[E0308]: mismatched types ... expected Box<dyn Animal>, found Cat`.)
  "The syntax starts to get a little messy."
- Now you have a dynamic polymorphic vector: pointers to cats and dogs on the heap. `animals.iter().for_each(|animal|
  animal.speak())`. At run time it follows a vtable: a table of pointers to where speak is implemented for each type.
  Wired up like C++, years of tuning, but still significantly slower than knowing every type at compile time.
- A `Box<dyn Animal>` can go over a channel if it can be sent: probably `dyn Animal + Send`. Serialisation crates
  handle it for you.
- Looks a lot like object-oriented programming, with one exception: Rust does not and (as far as the developers he
  spoke to say) never will support inheritance. No tree of person -> person with address -> person with a house.
  Compose instead: a person with a house field (an Option if they may not have one), an address field; traits on
  those parts if you want to swap behaviour. Do not overuse traits: you get in a tangle.
- Finding out which animal you have. Easiest: an enum of the kinds and a trait method that returns it. Then ask
  yourself: why separate Cat and Dog types at all? Maybe an enum of animal types (enums can have methods too).
- If you really need it (other people write types for your trait and you must recognise one): `std::any::Any`, a type
  that can stand for anything; you cast into it and out of it again (not the fastest).
  `trait DowncastableAnimal { fn speak(&self) { println!("No idea"); } fn as_any(&self) -> &dyn Any; }`: a default
  implementation (he has no idea what noise a tortoise makes), and by convention `as_any`, implemented the same way
  for every type: return `self`. Careful with `TypeId` comparisons: type ids are made at compile time and can change.
- `Vec<Box<dyn DowncastableAnimal>>` with a Cat and a Tortoise; `if let Some(t) =
  animal.as_any().downcast_ref::<Tortoise>()` (turbofish; `downcast_mut` for read-write). A guessing game: are you a
  tortoise? no; a cat? no ... Not scalable; generics do it better at compile time. Real run (`tr_downcast.out`): Meow,
  not a tortoise, No idea, I'm a tortoise.
- Operators are traits too: add, subtract, `+=`, multiply, divide ... `impl Add for Point { type Output = Point;
  fn add(self, rhs: Self) -> Self::Output { Point { x: self.x + rhs.x, y: self.y + rhs.y } } }`: the output may be a
  different type; `self` by value (not a reference); the right-hand side defaults to the same type. Then
  `let c = a + b`. Real run (`tr_add.out`): `Point { x: 4.0, y: 6.0 }`.
- Traits 101: think of them as interfaces; operators and debug printing are traits; they are everywhere, and crates.io
  likely has a trait for your common need. Do not go trait-crazy (30 traits on a user type). Overloaded operators
  must do what users expect: nothing stops you making + multiply, but it breeds bugs.
- Next: generics. Traits and generics are deeply tied; the whole standard library is structs, Vecs, traits and
  generics glued together.

## 2.4.8 4.7 Generics (19:29)
- Generics are metaprogramming: a template that the compiler cooks into concrete code. Intermediate Rust, "scouting on
  the edge of foundations", but good to know what they can do.
- Tired of `.to_string()` at every call? `fn just_print_it<T: ToString>(x: T) { println!("{}", x.to_string()) }`:
  angle brackets = a generic type, the colon = a trait it must implement. Inside, you only know it can become a
  String. `just_print_it("Hello")`, `just_print_it(5)`, a rhinoceros type would work too if it can become a string.
  Real run (`gen_print.out`). (note, real run `gen_no_tostring.out`: a `Rhino` with no Display: `error[E0277]: the
  trait bound Rhino: ToString is not satisfied`, help: Display is not implemented for Rhino.)
  His habit for user-facing code; a String passed in costs nothing (String to String is a no-op).
- `where` clause: the same rule after the signature, easier to read as rules pile up. Rules add up with `+`:
  `T: ToString + Debug` compiles only when T has both. Your own traits, built-in traits, number traits that support
  addition...
- Two parameters `x: T, y: T`: once T is inferred, it stays that type. ("Hello", 5) fails. Give y its own letter and
  its own where rule. (note, real run `gen_one_t.out`: `error[E0308]: mismatched types ... expected &str, found
  integer`, "expected all arguments to be this &str type because they need to match the type of this parameter".)
- Every new type passed in makes the compiler emit a whole new copy of the function: five types, five compiled
  copies. Generics can slow compiling and grow the binary a little; usually not worth worrying about.
  (note, real run: `std::any::type_name::<T>()` prints `this copy is for &str`, `i32`, `f64`.)
- A very common pattern: units. He mixes up degrees and radians. `struct Degrees(f32); struct Radians(f32);`
  `impl From<Radians> for Degrees` and `impl From<Degrees> for Radians`. From is one of the few traits that does more:
  the compiler gives you `.into()` for free. `Radians::from(behind_you)` and `let d: Degrees = radians.into()`.
  `fn sin(angle: impl Into<Radians>)`: degrees or radians in, converted before the maths. Also for time (Duration),
  distances, weights; millimetres for European customers, inches for American ones. Advanced: store one base unit
  (nanometres) and convert into many, avoiding some float error. This is the "new type" pattern: fewer unit bugs.
  Real run (`gen_angles.out`): `Radians(3.1415927)`, `Degrees(180.0)`, `sin(90 degrees) = 1`, `sin(PI/2 radians) = 1`.
- Something bigger: a HashMap that keeps every value for a key instead of replacing it: `HashMapBucket<K, V> { map:
  HashMap<K, Vec<V>> }`. Generics passed on to other generics: when you specialise the bucket, the HashMap inside is
  specialised too ("generics all the way down").
- `impl<K, V> HashMapBucket<K, V>`: the repeat lets you write other impls for specific key types later.
  `new()` returns Self (no need to spell the types; Rust ties them together and infers them at first use).
  `insert(&mut self, key: K, value: V)`: `self.map.entry(key).or_insert(Vec::new())` gives the bucket, or a new empty
  one; then `values.push(value)`.
- The compiler complains: a HashMap key must be comparable (Eq) and hashable (Hash). So `where K: PartialEq + Eq +
  std::hash::Hash`: the bucket now only exists for key types that can be keys. (note, real run `gen_no_bound.out`:
  `error[E0599]: the method entry exists for struct HashMap<K, Vec<V>>, but its trait bounds were not satisfied`:
  `K: Eq`, `K: Hash`.)
- Main: insert ("hello", 1), ("hello", 2), ("goodbye", 3); print with Debug: it first complains HashMapBucket is not
  Debug; `#[derive(Debug)]` works because HashMap is Debug. Real run (`gen_bucket.out`): hello: [1, 2], goodbye: [3].
  A few lines of code; every hello goes into the hello bucket, nothing lost.
- Generics go much further: rules, defaults, constant values inside generics, whole state machines, programs written
  almost entirely as metaprogramming (beyond this class). Axum's handlers that take a pool, a path ... are generics
  with an implementation for each possible extractor.
- Generics are compile time: layered generics slow compiling, but the compiler does the work up front and you get
  something easy to use and hard to misuse. Whole books exist on them: start simple, go deeper gradually.

## 2.4.9 4.8 Iterators (15:04)
- Used a lot already (iterators and streams). Now: how to build your own and what they are good for.
- Most collections (Vec, HashMap, VecDeque, most crates' collections) support them:
  `iter()` = references, the collection stays; `iter_mut()` = mutable references, change each item;
  `into_iter()` = destructive, each item moved out to you, the collection is gone afterwards;
  `drain()` (Vec) = moves items out too, but leaves the collection empty and usable.
  Real run (`it_four.out`): `1 2 3 <- iter`, `[10, 20, 30] <- after iter_mut`, drained, `v is now [], still usable:
  len 0`, `7 8 9 <- into_iter`. (note, real run `it_into_used.out`: using the Vec after `into_iter`:
  `error[E0382]: borrow of moved value: w`, note: into_iter takes ownership of the receiver.)
- Little memory cost: iterating works on references; collecting pointers is one pointer (32 or 64 bits) per item,
  usually smaller than the items. Do not be afraid to iterate, filter, map, keep pointers.
- Iterators are often a bit faster than the same for loop (not guaranteed), and they open the door to Rayon's parallel
  iterators (Book 6) to use every CPU.
- Your own iterator: `struct Counter { count, max }`, `new(max)` with count 0. Iterator is a trait: `type Item`
  (what each step yields) and `fn next(&mut self) -> Option<Self::Item>`: while count < max, increment and return
  Some, else None. "Very similar to a range." He expects 0 to 9, but incrementing first returns 1 to 10.
  Real run (`it_counter.out`): `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]`.
- When the number of items is known: `impl ExactSizeIterator` with `len()` (here `self.max`). A hint for the loop
  code: the compiler may unroll the loop or check for the end less often. Sometimes faster, sometimes not.
  Real run: `len 10`; (note: `Counter::new(10).filter(|n| n % 2 == 0).sum()` = 30: every iterator method comes free
  with next. Without ExactSizeIterator, `.len()` does not exist: real run `it_len.out`, E0599, the help names
  ExactSizeIterator.)
- An iterator for the HashMapBucket of 2.4.8: decide first what to walk (keys only? every key with every value? values
  only?). He walks every key with every value and pastes the code ("to reduce the number of times I type it wrong").
- `HashMapBucketIter` stores: an iterator over the map (`hash_map::Iter<'a, K, Vec<V>>`), the current map entry (key
  and its Vec), and the index in that Vec. It carries a lifetime `'a`: it keeps references into the map, so the map
  must outlive the iterator (Book 10). `Item = (&'a K, &'a V)`.
- `iter()` on the bucket builds it: the map's iterator, its first entry, index 0.
- `next()`: if the index is still inside the current Vec, return (key, that value) and move the index on; otherwise
  ask the map for the next key, index back to 0, and look again; when the map has no key left, None. "Mildly
  terrifying code": he wants you to see the process, not write it reliably yet; a debugger helps to follow it. Mine is
  written as a loop with `?` (same steps, shorter).
  Real run (`it_bucket.out`): `goodbye: 3`, `hello: 1`, `hello: 2`. A HashMap does not keep an order: his run also
  came out goodbye first.
- 81 lines in his file: your own HashMap with buckets. Library code gets complicated, but main stays readable: the art
  of Rust is a complicated inside behind an easy facade. Generic, so it works for elephants and cats alike.

## 2.4.10 4.9 Cycles and the Difficulty of Linked Lists (6:52)
- Reference counting always brings some problems. A near-famous article, "Learning Rust With Entirely Too Many Linked
  Lists" (linked in the curriculum), is worth a read: the author over-complicates on purpose to make a point, and at
  the end says the standard library already has `std::collections::LinkedList`. On modern computers a linked list is
  usually slower than a Vec: mostly you do not want one.
- A plain linked list with Rc and RefCell: `Node { value: i32, next: RefCell<Option<Rc<Node>>> }` (RefCell so you can
  borrow and edit without synchronisation), and Drop on Node prints, to see it is cleaned up. Tail = node 1, nothing
  after; head = node 2 pointing at a clone of the tail; print head.
  Real run (`ls_list.out`): `head = Node { value: 2, next: RefCell { value: Some(Node { value: 1, ... None ...`, then
  `Dropping node with value 2`, `Dropping node with value 1`. "A little messy", but cleaned up perfectly.
- The classic way to annoy Rustaceans: turn the list into a circle (the tail points back at the head). Printing it now
  loops forever, overflows the stack and crashes. Real run (`ls_cycle_print.out`): the Debug print goes round and
  round for 33,772 characters, then `thread 'main' has overflowed its stack`, exit code 0xC00000FD.
- Without the print the program ends, and not a single drop fires: the tail holds the head, the head holds the tail;
  the counts never reach zero; the memory is never freed (a leak in safe Rust). Real run (`ls_cycle.out`): `owners:
  head 2, tail 2`, `end of main`, nothing dropped.
- Advice one: do not make cycles ("it hurts when I do this" - "then don't do that"). Mostly you do not need a circle
  of reference counts; if one appears, it was probably a mistake.
- Advice two: a weak reference. `NextNode` becomes an enum: None, Strong(Rc<Node>), Weak(Weak<Node>). A Weak comes
  from `Rc::downgrade` and does not count as an owner; you cannot reach the data until you check it still exists
  ("quite a mouthful, something you will not do very often, I hope").
  Real run (`ls_weak.out`): the head prints once (the back link shows as `Weak((Weak))`), `owners: head 1 (+1 weak),
  tail 2`; every node is dropped. (note: added the check: `upgrade()` gives `Some(2)` while the head lives and `None`
  after `drop(head)`.)
- Downside: weak links do not keep anything alive. Something else must hold the nodes (often a Vec of nodes, and then
  you store indices: "why use pointers at all?", which is what many solutions do). Or a doubly linked list: strong
  links one way, weak links back, so no step makes a cycle; each use of a weak link needs the check first.
- Rare problem; other languages have it too (C#'s reference-counted types). Mostly: avoid it. If you need weak
  pointers, they exist.
