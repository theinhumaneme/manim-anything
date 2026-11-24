"""Check which General American phonemes (CMU ARPAbet, 39) a passage covers."""
import re, sys, cmudict
D = cmudict.dict()
ALL = "AA AE AH AO AW AY B CH D DH EH ER EY F G HH IH IY JH K L M N NG OW OY P R S SH T TH UH UW V W Y Z ZH".split()
def phones(text):
    seen, missing_words = {}, []
    for w in re.findall(r"[a-z']+", text.lower()):
        prons = D.get(w) or D.get(w.strip("'"))
        if not prons:
            missing_words.append(w); continue
        for p in prons[0]:
            p = re.sub(r"\d", "", p)
            seen.setdefault(p, w)
    return seen, missing_words
text = open(sys.argv[1]).read()
seen, unk = phones(text)
words = len(re.findall(r"[A-Za-z']+", text))
print(f"words: {words} (~{words/2.7:.0f} s at the narration pace)")
print("covered:", len([p for p in ALL if p in seen]), "/ 39")
print("missing:", [p for p in ALL if p not in seen] or "none")
print("not in dictionary:", unk or "none")
for p in ALL:
    if p in seen: print(f"  {p:3s} e.g. '{seen[p]}'")
