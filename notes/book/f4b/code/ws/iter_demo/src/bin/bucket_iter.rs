// 2.4.9: an iterator for the generic HashMapBucket of 2.4.8: every key with every value.
use std::collections::HashMap;

#[derive(Debug)]
struct HashMapBucket<K, V> {
    map: HashMap<K, Vec<V>>,
}

impl<K, V> HashMapBucket<K, V>
where
    K: PartialEq + Eq + std::hash::Hash,
{
    fn new() -> Self {
        HashMapBucket { map: HashMap::new() }
    }

    fn insert(&mut self, key: K, value: V) {
        let values = self.map.entry(key).or_insert(Vec::new());
        values.push(value);
    }

    fn iter(&self) -> HashMapBucketIter<'_, K, V> {
        let mut key_iter = self.map.iter();
        let current_map_entry = key_iter.next();
        HashMapBucketIter { key_iter, current_map_entry, current_vec_index: 0 }
    }
}

// where the walk has got to: which key, and which slot in that key's Vec
struct HashMapBucketIter<'a, K, V> {
    key_iter: std::collections::hash_map::Iter<'a, K, Vec<V>>,
    current_map_entry: Option<(&'a K, &'a Vec<V>)>,
    current_vec_index: usize,
}

impl<'a, K, V> Iterator for HashMapBucketIter<'a, K, V> {
    type Item = (&'a K, &'a V);

    fn next(&mut self) -> Option<Self::Item> {
        loop {
            // no key left: the walk is over
            let (key, values) = self.current_map_entry?;
            // still values in this bucket: hand out the next one
            if self.current_vec_index < values.len() {
                let value = &values[self.current_vec_index];
                self.current_vec_index += 1;
                return Some((key, value));
            }
            // bucket empty: move to the next key, back to slot 0
            self.current_map_entry = self.key_iter.next();
            self.current_vec_index = 0;
        }
    }
}

fn main() {
    let mut my_buckets = HashMapBucket::new();
    my_buckets.insert("hello", 1);
    my_buckets.insert("hello", 2);
    my_buckets.insert("goodbye", 3);
    for (key, value) in my_buckets.iter() {
        println!("{key}: {value}");
    }
}
