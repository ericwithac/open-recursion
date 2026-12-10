# Paired-review pilot input commitment

This contributor-run study follows the [proposed registration](../../../../prereg/PRE-0001.yaml) on the personal fork. The roster contains 48 randomly assigned opaque case IDs. The commitment records SHA-256 of the sealed case packets, key, order, model assignments, serving specification and analysis code before the first pilot request. The operator retains the original bytes for release after blind grading.

The volunteer human grader is ericwithac, who requested the study and provides the hardware. They confirmed that they did not design the protocol, author the cases or operate the reviewers and declared no other relevant interests. Codex (GPT-6) authored the fictional cases, prepared the commitments and operates the fixed-model calls.

The private input commit is `f87b65ee7a3af8898610882a0132697e4d4a7b03`.

## After inference

The [response commitment](response-commitment.json) records four file digests
after the blank workbook was delivered and before any human grades were locked.
The wire manifest lists a SHA-256 digest for every file in each of the 144
planned slot directories. The other digests identify the 87 shuffled grading
cards, their worksheet locations, and the original blank workbook. Readers
can compare the exact file bytes with these digests when those artifacts are
disclosed. The model-to-answer assignments stay with the custodian during grading.
