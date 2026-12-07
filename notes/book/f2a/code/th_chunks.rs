fn main() {
    const N_THREADS: usize = 8;
    let to_add: Vec<u32> = (0..5000).collect();

    // what the video typed
    let chunks = to_add.chunks(N_THREADS);
    println!("chunks({N_THREADS})   -> {} chunks -> {} threads", chunks.len(), chunks.len());

    // what it meant: 8 chunks
    let size = to_add.len().div_ceil(N_THREADS);
    let chunks = to_add.chunks(size);
    println!("chunks({size}) -> {} chunks -> {} threads", chunks.len(), chunks.len());
}
