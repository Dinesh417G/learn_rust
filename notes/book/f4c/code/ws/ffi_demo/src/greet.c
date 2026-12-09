// C that calls back into Rust: hello() is written in Rust (main.rs)
void hello(const char *name);

void c_says_hello(void) {
    hello("from C");
}
