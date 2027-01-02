import random
S=[f"S{i:02d}" for i in range(1,31)]; rep=sorted(random.Random(20261229).sample(S,10))
w=[f"{s}:{a}:{m}:1" for s in S[4:] for a in "CBN" for m in("opus","neon")]+[f"{s}:C:{m}:2" for s in rep for m in("opus","neon")]
w.remove("S05:C:opus:1"); random.Random(1).shuffle(w); print(*w)
