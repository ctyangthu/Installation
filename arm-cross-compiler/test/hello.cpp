#include <iostream>
#include <string>
#include <vector>

int main() {
    std::vector<std::string> msgs = {"Hello", "from", "ARM", "C++!"};
    for (const auto& w : msgs) {
        std::cout << w << " ";
    }
    std::cout << std::endl;
    std::cout << "sizeof(long) = " << sizeof(long) << " bytes" << std::endl;
    return 0;
}
