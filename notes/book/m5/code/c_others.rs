use std::collections::{BTreeMap, BTreeSet, BinaryHeap, HashSet, LinkedList, VecDeque};
fn main() {
    let mut wash = VecDeque::new();           // car-wash line: both ends
    wash.push_back("bus"); wash.push_back("car"); wash.push_front("ambulance");
    println!("VecDeque front out: {:?}", wash.pop_front());

    let mut convoy = LinkedList::new();       // a convoy, linked nose to tail
    convoy.push_back("truck 1"); convoy.push_back("truck 2");
    println!("LinkedList: {:?}", convoy);

    let banned: HashSet<&str> = ["TN07", "TN07", "KA01"].into_iter().collect();
    println!("HashSet (no repeats): {} plates", banned.len());

    let mut urgent = BinaryHeap::new();       // biggest number leaves first
    urgent.push(2); urgent.push(9); urgent.push(5);
    println!("BinaryHeap pop: {:?}", urgent.pop());

    let board: BTreeMap<&str, u32> = [("TN03", 12), ("KA01", 50), ("MH12", 7)].into_iter().collect();
    println!("BTreeMap (sorted keys): {:?}", board);
    let zones: BTreeSet<u32> = [30, 10, 20, 10].into_iter().collect();
    println!("BTreeSet (sorted, no repeats): {:?}", zones);
}
