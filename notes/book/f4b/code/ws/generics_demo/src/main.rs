// 2.4.8: a generic function: any T that can become a String. No more .to_string() at every call.
use std::fmt::Debug;

fn just_print_it<T: ToString>(x: T) {
    println!("{}", x.to_string());
}

// the same rule written with where; two rules joined with +
fn print_and_debug<T>(x: T)
where
    T: ToString + Debug,
{
    println!("{} / {:?}", x.to_string(), x);
}

// two parameters that may be different types: one letter each
fn print_two<T, U>(x: T, y: U)
where
    T: ToString,
    U: ToString,
{
    println!("{} and {}", x.to_string(), y.to_string());
}

// note: the compiler makes one copy of a generic fn for every type it is used with
fn which_copy<T>(_x: T) {
    println!("this copy is for {}", std::any::type_name::<T>());
}

fn main() {
    just_print_it("Hello");
    just_print_it(5);
    print_and_debug(3.5);
    print_two("Hello", 5);
    which_copy("Hello");
    which_copy(5);
    which_copy(3.5);
}
