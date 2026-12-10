#include <thread>
#include <vector>
#include <iostream>

int main() {
    std::vector<std::thread> handles;
    for (int i=0; i<8; ++i) {
        handles.push_back(
            std::thread([i]() { std::cout << "Hello World" << i << "\n"; })
        );
    }
    for (int i=0; i<handles.size(); i++) {
        handles[i].join();
    }
    return 0;
}
