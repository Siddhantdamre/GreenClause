import sys,time,csv,random,logging; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import safeload,torch,transformers
from transformers import GPT2LMHeadModel,GPT2Config
from tokenizers import ByteLevelBPETokenizer
transformers.logging.set_verbosity_error(); torch.set_num_threads(1); D='/tmp/ep/hard/data/'
def model(f,L):
    m=GPT2LMHeadModel(GPT2Config(n_layer=L)); sd=safeload.load(D+f); sd={(k if k.startswith(('transformer.','lm_head')) else 'transformer.'+k):v for k,v in sd.items() if not k.endswith('attn.bias')}
    r=m.load_state_dict(sd,strict=False); m.tie_weights(); return m.eval()
def paras(split):
    if split=="imdb":
        import glob
        t=ByteLevelBPETokenizer(D+"vocab.json",D+"merges.txt"); return [t.encode(open(f).read().replace("<br />"," ")).ids for f in sorted(glob.glob("/tmp/ep/hard/imdb/x/imdb/test/*/*.txt"))[::10]]
    t=ByteLevelBPETokenizer(D+'vocab.json',D+'merges.txt'); out=[]
    csv.field_size_limit(10**9)
    for row in csv.reader(open(D+f'wikitext-2/{split}.csv')):
        for line in row[0].split('\n'):
            if len(line)>400 and not line.strip().startswith('='): out.append(t.encode(line).ids)
    return out
class LM:
    """options come from the generation settings the library documents for exact (greedy) decoding"""
    def __init__(s,big='distil'):
        s.m=model('gpt2.bin',12) if big=='gpt2' else model('distil.bin',6); s.a=model('distil.bin',6) if big=='gpt2' else None
    def options(s):
        o=[('prompt_lookup_num_tokens',v) for v in(2,3,5,8,12)]+[('max_matching_ngram_size',v) for v in(1,3,4)]+[('cache_implementation',v) for v in('static','offloaded','quantized')]+[('use_cache',False)]
        if s.a: o+=[('assistant',v) for v in(2,4,8)]
        return o
    def run(s,x,cfg,limit=None):
        ids,n=x; k=dict(cfg)
        if 'max_matching_ngram_size' in k: k.setdefault('prompt_lookup_num_tokens',5)
        if 'assistant' in k: v=k.pop('assistant'); k.pop('prompt_lookup_num_tokens',0); k.pop('max_matching_ngram_size',0); s.a.generation_config.num_assistant_tokens=v; k['assistant_model']=s.a
        i=torch.tensor([ids]); t=time.thread_time()
        try:
            with torch.inference_mode(): r=s.m.generate(i,attention_mask=torch.ones_like(i),max_new_tokens=n,do_sample=False,pad_token_id=50256,eos_token_id=None,**({'max_time':limit} if limit else {}),**k)[0].tolist(); ok=len(r)==len(ids)+n
        except Exception as e: r,ok=repr(e),False
        return r,time.thread_time()-t,ok
def stream(split,rng,n=24):
    p=paras(split)
    while True:
        a=rng.choice(p); L=rng.choice([64,128,192])
        if len(a)>=L: yield (a[:L],n)
def kind(x): return str(len(x[0]))
def same(a,b): return 0.0 if a==b else 1.0
