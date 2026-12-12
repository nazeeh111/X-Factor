// Single-prompt, local CPU reference with no persistent conversational memory.
#include "llama.h"
#include <iostream>
#include <iterator>
#include <string>
#include <vector>
int main(int argc, char** argv) {
    if (argc != 5) return 2;
    auto limit = std::stoi(argv[3]);
    auto seed = std::stoul(argv[4]);
    if (limit <= 0 || limit > 4096) return 2;
    std::string text(std::istreambuf_iterator<char>(std::cin), {});
    if (text.size() > 131072) return 2;
    ggml_backend_load_all_from_path(argv[1]);
    llama_backend_init();
    auto params=llama_model_default_params();
    params.n_gpu_layers=0;
    auto m=llama_model_load_from_file(argv[2],params);
    if (!m) return 3;
    auto vocab=llama_model_get_vocab(m);
    auto setup=llama_context_default_params();
    setup.n_ctx=8192;
    setup.n_batch=512;
    setup.n_threads=setup.n_threads_batch=1;
    auto ctx=llama_init_from_model(m,setup);
    if (!ctx) return 3;
    std::vector<llama_token> ids(setup.n_ctx);
    int count=llama_tokenize(vocab,text.data(),text.size(),ids.data(),ids.size(),false,true);
    if (count < 1 || count+limit > (int)ids.size()) return 4;
    for(int start=0;start<count;start+=setup.n_batch) {
        if (llama_decode(ctx,llama_batch_get_one(ids.data()+start,std::min<int>(count-start,setup.n_batch)))) return 5;
    }
    auto chain=llama_sampler_chain_init(llama_sampler_chain_default_params());
    llama_sampler_chain_add(chain,llama_sampler_init_top_k(20));
    llama_sampler_chain_add(chain,llama_sampler_init_top_p(0.8f,1));
    llama_sampler_chain_add(chain,llama_sampler_init_temp(0.7f));
    llama_sampler_chain_add(chain,llama_sampler_init_dist(seed));
    int n=0;
    while(n < limit) {
        auto t=llama_sampler_sample(chain,ctx,-1);
        ++n;
        if (llama_vocab_is_eog(vocab,t)) break;
        char buf[4096];
        int k=llama_token_to_piece(vocab,t,buf,sizeof buf,0,false);
        if(k<0) return 6;
        std::cout.write(buf,k).flush();
        if(n < limit && llama_decode(ctx,llama_batch_get_one(&t,1))) return 7;
    }
    llama_sampler_free(chain);
    llama_free(ctx);
    llama_model_free(m);
    llama_backend_free();
    std::cerr<<"\nTOKENS "<< count << " " << n <<"\n";
}
