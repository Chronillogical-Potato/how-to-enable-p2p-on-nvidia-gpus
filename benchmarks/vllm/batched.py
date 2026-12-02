"""Generation for many chats at once, and prompt reading, in vLLM with tensor parallel: tokens per second.
usage: batched.py <model dir> <out json> --tp 2 --batches 1,8,32 [--gpu-mem 0.35] [--tokens 256] [--rounds 3]
                  [--custom-ar] [--prefill N:LEN] [--no-prefix-cache] [--max-len 1024] [--tokens-out file]
vLLM's own all-reduce (its custom all-reduce) stays off unless --custom-ar is given, so NCCL (the library given by
LD_PRELOAD / VLLM_NCCL_SO_PATH, else vLLM's own copy) carries every exchange. For each batch size: that many short
prompts at once, --tokens tokens each with ignore_eos, greedy; one warm-up, then --rounds timed rounds. --prefill N:LEN
adds a prompt test: N different prompts of LEN random tokens, one token generated, prompt tokens per second; use it
with --no-prefix-cache, or later rounds would hit vLLM's prefix cache. --tokens-out writes the generated token ids of
each batch's first round. Prints one line per test and writes every round to <out json>.
Used for the two-RTX-3090 report in README.md."""
import argparse, json, os, time

ap = argparse.ArgumentParser()
ap.add_argument('model'); ap.add_argument('out')
ap.add_argument('--tp', type=int, default=2)
ap.add_argument('--batches', default='64,128')
ap.add_argument('--gpu-mem', type=float, default=0.35)
ap.add_argument('--tokens', type=int, default=256)
ap.add_argument('--rounds', type=int, default=3)
ap.add_argument('--custom-ar', action='store_true')
ap.add_argument('--tokens-out', default='')
ap.add_argument('--prefill', default='')
ap.add_argument('--no-prefix-cache', action='store_true')
ap.add_argument('--max-len', type=int, default=1024)
a = ap.parse_args()

from vllm import LLM, SamplingParams
llm = LLM(model=a.model, tensor_parallel_size=a.tp, gpu_memory_utilization=a.gpu_mem, disable_custom_all_reduce=not a.custom_ar,
          max_model_len=a.max_len, seed=0, enforce_eager=False, enable_prefix_caching=not a.no_prefix_cache)
sp = SamplingParams(temperature=0, max_tokens=a.tokens, seed=0, ignore_eos=True)
res = {'custom_ar': a.custom_ar, 'nccl': os.environ.get('VLLM_NCCL_SO_PATH', ''), 'env': {k: v for k, v in os.environ.items() if k.startswith('NCCL_')}}
tokens = {}
for b in [int(x) for x in a.batches.split(',')]:
    prompts = [f'Write a short story about the number {i}.' for i in range(b)]
    llm.generate(prompts[:min(b, 8)], SamplingParams(temperature=0, max_tokens=16, seed=0))  # warm-up
    rates = []
    for r in range(a.rounds):
        t = time.perf_counter()
        outs = llm.generate(prompts, sp, use_tqdm=False)
        dt = time.perf_counter() - t
        n = sum(len(o.outputs[0].token_ids) for o in outs)
        rates.append(n / dt)
        if r == 0: tokens[f'batch{b}'] = [list(o.outputs[0].token_ids) for o in outs]
    res[f'batch{b}'] = rates
    print(f'batch {b}: ' + ' '.join(f'{x:.1f}' for x in rates) + ' tok/s', flush=True)
if a.prefill:
    import random
    pn, pl = (int(x) for x in a.prefill.split(':'))
    rng = random.Random(0)
    pp = [{'prompt_token_ids': [rng.randrange(1000, 30000) for _ in range(pl)]} for _ in range(pn)]
    sp1 = SamplingParams(temperature=0, max_tokens=1, seed=0)
    llm.generate(pp[:2], sp1, use_tqdm=False)  # warm-up
    rates = []
    for r in range(a.rounds):
        t = time.perf_counter()
        llm.generate(pp, sp1, use_tqdm=False)
        rates.append(pn * pl / (time.perf_counter() - t))
    res[f'prefill{pn}x{pl}'] = rates
    print(f'prefill {pn}x{pl}: ' + ' '.join(f'{x:.1f}' for x in rates) + ' prompt tok/s', flush=True)
json.dump(res, open(a.out, 'w'), indent=1)
if a.tokens_out:
    json.dump(tokens, open(a.tokens_out, 'w'))
