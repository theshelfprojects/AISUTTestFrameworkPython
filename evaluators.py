from typing import List
import re


def normalize_text(s: str) -> str:
    """Lowercase, remove punctuation, and normalize whitespace."""
    s = s.lower()
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def exact_match(expected: str, actual: str) -> bool:
    return normalize_text(expected) == normalize_text(actual)


def _tokens(s: str) -> List[str]:
    return normalize_text(s).split()


def f1_score(expected: str, actual: str) -> float:
    """Compute token-level F1 score between expected and actual strings."""
    exp_tokens = _tokens(expected)
    act_tokens = _tokens(actual)
    if not exp_tokens and not act_tokens:
        return 1.0
    if not exp_tokens or not act_tokens:
        return 0.0
    common = 0
    # token counts
    from collections import Counter

    exp_counts = Counter(exp_tokens)
    act_counts = Counter(act_tokens)
    for t, c in exp_counts.items():
        common += min(c, act_counts.get(t, 0))
    if common == 0:
        return 0.0
    precision = common / sum(act_counts.values())
    recall = common / sum(exp_counts.values())
    if precision + recall == 0:
        return 0.0
    return 2 * (precision * recall) / (precision + recall)


# Simple unigram BLEU (precision only) with brevity penalty
def bleu_score(expected: str, actual: str) -> float:
    """Return a simple unigram-precision BLEU with brevity penalty (no smoothing)."""
    ref = _tokens(expected)
    hyp = _tokens(actual)
    if not hyp:
        return 0.0
    from collections import Counter

    ref_counts = Counter(ref)
    hyp_counts = Counter(hyp)
    common = 0
    for t, c in hyp_counts.items():
        common += min(c, ref_counts.get(t, 0))
    precision = common / sum(hyp_counts.values())
    # brevity penalty
    import math

    if len(hyp) > len(ref):
        bp = 1.0
    elif len(hyp) == 0:
        bp = 0.0
    else:
        bp = math.exp(1 - len(ref) / len(hyp))
    return bp * precision


# ROUGE-L using longest common subsequence (LCS)

def _lcs(a: List[str], b: List[str]) -> int:
    # dynamic programming LCS length
    m, n = len(a), len(b)
    if m == 0 or n == 0:
        return 0
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m - 1, -1, -1):
        for j in range(n - 1, -1, -1):
            if a[i] == b[j]:
                dp[i][j] = 1 + dp[i + 1][j + 1]
            else:
                dp[i][j] = max(dp[i + 1][j], dp[i][j + 1])
    return dp[0][0]


def rouge_l(expected: str, actual: str) -> float:
    r_tokens = _tokens(expected)
    h_tokens = _tokens(actual)
    if not r_tokens and not h_tokens:
        return 1.0
    if not r_tokens or not h_tokens:
        return 0.0
    lcs_len = _lcs(r_tokens, h_tokens)
    if lcs_len == 0:
        return 0.0
    precision = lcs_len / len(h_tokens)
    recall = lcs_len / len(r_tokens)
    if precision + recall == 0:
        return 0.0
    return (2 * precision * recall) / (precision + recall)
