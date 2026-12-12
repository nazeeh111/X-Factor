// Optional token counts on the locally available vocabulary. No inference or chat template.
#include "llama.h"
#include <iostream>
#include <string>
#include <vector>

int main(int argc, char** argv) {
    if (argc != 3) return 2;
    ggml_backend_load_all_from_path(argv[1]);
    llama_backend_init();
    auto params = llama_model_default_params();
    params.vocab_only = true;
    params.n_gpu_layers = 0;
    auto model = llama_model_load_from_file(argv[2], params);
    if (!model) return 3;
    auto vocab = llama_model_get_vocab(model);
    for (std::string text; std::getline(std::cin, text); ) {
        if (text.empty() || text.size() > 1048576) return 4;
        std::vector<llama_token> ids(text.size() + 64);
        int count = llama_tokenize(vocab, text.data(), text.size(), ids.data(), ids.size(), false, false);
        if (count <= 0) return 5;
        std::cout << count << '\n';
    }
    llama_model_free(model);
    llama_backend_free();
}
