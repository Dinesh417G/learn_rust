use pyo3::prelude::*;

#[pymodule]
#[pyo3(name = "mypylib")]
fn mypylib(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(say_hello, m)?)?;
    m.add_function(wrap_pyfunction!(sum_mod7, m)?)?;
    m.add_function(wrap_pyfunction!(add_one, m)?)?;
    m.add_function(wrap_pyfunction!(add_one_all, m)?)?;
    Ok(())
}

#[pyfunction]
fn say_hello() -> PyResult<String> {
    Ok("Hello, world!".to_string())
}

/// Heavy work in one call: the sum of i*i mod 7 for i below n.
#[pyfunction]
fn sum_mod7(n: u64) -> u64 {
    (0..n).map(|i| i * i % 7).sum()
}

/// A tiny job: one number in, one number out (one border crossing per number).
#[pyfunction]
fn add_one(x: i64) -> i64 {
    x + 1
}

/// The same job for a whole list in one crossing.
#[pyfunction]
fn add_one_all(v: Vec<i64>) -> Vec<i64> {
    v.into_iter().map(|x| x + 1).collect()
}
