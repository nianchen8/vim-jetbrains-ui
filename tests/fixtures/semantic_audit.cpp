#include <string>
#include <vector>

namespace demo {

enum class Color {
    red,
    green,
};

template <typename T>
struct Box {
    T value;

    explicit Box(T initial) : value(initial) {}

    T get() const {
        return value;
    }
};

constexpr int square(int value) {
    return value * value;
}

class Counter {
public:
    int increment(int step) {
        total += step;
        return total;
    }

private:
    int total = 0;
};

}  // namespace demo

int main() {
    demo::Box<int> box{3};
    demo::Counter counter;
    const auto result = counter.increment(box.get());
    return demo::square(result);
}
