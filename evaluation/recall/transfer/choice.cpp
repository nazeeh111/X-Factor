// One isolated next-token classification with four explicit labels.
// Compile against the pinned llama.cpp SDK, using the CPU back end.
#include "llama.h"
#include <cmath>
#include <iomanip>
#include <iostream>
#include <iterator>
#include <string>
#include <vector>

int main(int argc, char ** argv) {
    if (argc != 2) return 2;
    std::string prompt(std::istreambuf_iterator<char>(std::cin), {});
    if (prompt.empty() || prompt.size() > 65536) return 2;
    llama_backend_init();
    auto options = llama_model_default_params();
    options.n_gpu_layers = 0;
    auto model = llama_model_load_from_file(argv[1], options);
    if (!model) return 3;
    auto vocab = llama_model_get_vocab(model);
    std::vector<llama_token> tokens(1024);
    int n = llama_tokenize(vocab, prompt.data(), prompt.size(), tokens.data(), tokens.size(), false, true);
    if (n < 1 || n > 1024) return 4;
    auto setup = llama_context_default_params();
    setup.n_ctx = 1024;
    setup.n_batch = 256;
    setup.n_threads = setup.n_threads_batch = 1;
    auto ctx = llama_init_from_model(model, setup);
    if (!ctx) return 5;
    auto batch = llama_batch_ext_init(ctx);
    if (!batch) return 5;
    for (int i=0; i<n; ++i) {
        llama_pos pos = i;
        int j = llama_batch_ext_add_token(batch, 0, tokens[i]);
        if (j < 0) return 6;
        llama_batch_ext_set_pos(batch, j, &pos);
        if (i+1==n || j==255) {
            llama_batch_ext_set_output_logits(batch, j, true);
            if (llama_process(ctx, LLAMA_PROCESS_TYPE_DECODE, batch)) return 6;
            llama_batch_ext_clear(batch);
        }
    }
    const float * logits = llama_get_logits_ith(ctx,-1);
    if (!logits) return 7;
    std::cout << n << std::setprecision(10);
    for (char label : std::string("ABCD")) {
        llama_token id;
        if (llama_tokenize(vocab,&label,1,&id,1,false,false)!=1 || !std::isfinite(logits[id])) return 8;
        std::cout << ' ' << logits[id];
    }
    std::cout << '\n';
    llama_batch_ext_free(batch);
    llama_free(ctx);
    llama_model_free(model);
    llama_backend_free();
}
