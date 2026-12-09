mod generated;
#[rustfmt::skip]
mod limits {
    pub const X_MAX:   i32 =   500;
    pub const Z_MAX:   i32 =  -200;
    pub const W_MAX:   i32 =   400;
}
fn  main( ){let axes=vec![("x",limits::X_MAX),("z",limits::Z_MAX),("w",limits::W_MAX)];
for (name,max) in &axes {println!("{name} max {max}");}
        println!("{}",generated::banner());}
