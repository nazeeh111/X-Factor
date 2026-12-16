// Demonstrate the trust boundary between the supplied node builder and
// its balance check. No malformed subdivision can supply a parent array.
#include "audited_checker.inc"
int main() {
    // Interpret the three vertices as 0, (1,0,0) and (0,1,0).
    // The third pays its deficit by charging the second, an incomparable vertex.
    std::vector<certificate::Node> nodes = {
        {0, {-1,-1,-1}}, {1, {0,-1,-1}}, {-1, {-1,1,-1}, {0,1,0}}};
    certificate::validate(nodes);
    nodes.at(2).parent[1]=0;
    try {
        certificate::validate(nodes);
    } catch (const std::runtime_error& e) {
        if (std::string(e.what())!="Unpaid deficit") return 2;
        std::cout<<"miswired=accepted correct=unpaid\n";
        return 0;
    }
    return 1;
}
