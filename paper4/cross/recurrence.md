# Exact disagreement rate for a published palindrome program

This analysis concerns the [pinned palindrome2 example, lines 9–45](https://github.com/awmorp/turing/blob/896a32029b6cfe861ada2501cedb83910b16f525/machines/palindrome2.txt#L9-L45) and the [exact-before-wildcard lookup](https://github.com/awmorp/turing/blob/896a32029b6cfe861ada2501cedb83910b16f525/jsturing.js#L388-L406). It arose after inspecting the data. The result concerns one source table, independently of a UTM. We do not ascribe it to the JavaScript simulator or to another version of the example.

## Claim

For words of exact length n, let E(n) be the number of disagreements between the published table and equality with reversal. The base counts E(0) through E(5) are 0, 0, 0, 0, 2, 0. For n ≥ 6,

$$
E(n)=2^{n-3}+2E(n-4).
$$

Consequently the fraction of words misclassified under the uniform distribution on strings of length n tends to 1/7. Any interpreter faithfully reproducing these verdicts on the entire domain inherits the same discrepancy rate. Testing a finite grid does not establish such faithfulness for arbitrary inputs.

## Control analysis

Begin in control 0 at the leftmost symbol of an isolated nonempty binary word w, with blank cells on both sides. For the empty word begin on a blank. Index symbols from zero. The first phase erases the left endpoint and checks the right endpoint. Empty and singleton words are accepted. For length at least two, unequal endpoints cause rejection. Equal endpoints are both erased and the head enters control 3 immediately left of the erased right endpoint. If at most one symbol remains, the machine accepts. Now take n ≥ 4 and assume the endpoints are equal.

1. If the penultimate symbol is zero, control 3 erases it and enters 4o. The scan crosses every remaining symbol to the left, then moves right onto position 1. Control 5o rejects a one there. A zero is erased and control 0 starts again on the interior substring with two symbols removed at each end. The erased cells isolate that substring. This produces two copies of each disagreement at length n − 4, one for each outer symbol.
2. If the penultimate symbol is one, control 3 erases it and enters 4i at index n − 3. This position is nonblank. The published wildcard entry on line 37 moves left once into control 5i at n − 4. For n = 4 the cell is the erased left endpoint, so the machine accepts. This accounts for the two erroneous words 0010 and 1011. For n ≥ 5 a zero at n − 4 causes rejection. A one is erased and control 0 starts at n − 3. Its two neighboring cells at n − 4 and n − 2 are now blank. Control 0 erases this isolated symbol and the subsequent scan accepts, irrespective of symbols further left. For n = 5 the compared index is 1, which is precisely the correct opposite endpoint.

These cases cover all inputs, prove termination by descent and establish the base counts.

## Counting the mistakes

For n ≥ 6, consider the second branch. The accepted strings have equal endpoints, a one at n − 2 and a one at n − 4. The three independent bit constraints leave exactly 2^(n−3) strings. A palindrome is determined by its first ⌈n/2⌉ bits. Among palindromes the mirror pairs containing n − 2 and n − 4 are distinct for n ≥ 6, allowing a singleton at the center. Fixing those two bits gives r = 2^(⌈n/2⌉−2) palindromes. This count is the same for either value at n − 4. Thus the second branch contributes 2^(n−3) − r false positives and r false negatives. Including the first branch, the exact counts are

$$
P(n)=2^{n-3}-r+2P(n-4),\qquad N(n)=r+2N(n-4).
$$

Adding gives the claimed recurrence. Set e(n) = E(n)/2ⁿ. Then e(n) = 1/8 + e(n − 4)/8. Subtracting 1/7 leaves a factor 1/8 at each reduction. All four residue classes converge to 1/7. This is a statement about a specified counting measure. It gives no estimate of the prevalence of defects in other programs.

The two classes have very different limiting errors. Among palindromes of length n, the rejected fraction f(n) = N(n)/2^⌈n/2⌉ obeys f(n) = 1/4 + f(n − 4)/2. Its limit is 1/2. Since palindromes are a vanishing fraction of all binary words, the false-positive rate among non-palindromes tends to 1/7. Thus the aggregate uniform rate can obscure half of the positive class in the limit. At length 10 the source rejects 12 of 32 palindromes, with 144 errors among all 1,024 inputs.

## One change and two checks

Changing the wildcard target from 5i to 4i restores a complete leftward scan. With that change both second-symbol branches compare true opposite endpoints. Each successful comparison preserves the palindrome predicate on the remaining substring, and any mismatch rejects. Descent and the empty or singleton cases therefore prove the corrected table recognizes exactly binary palindromes. See the longer [invariant argument](../../source_case/invariant.md).

The [finite check](recurrence.py) compares the branch analysis against the unexpanded source syntax on every binary word through length 14. It checks both tables and both counts for 32,767 words per table. See [lengths.tsv](lengths.tsv). The JFLAP experiment only goes through length 10 and is separate from this source check. These are mathematical arguments accompanied by executable checks, without a proof assistant for the program semantics.
