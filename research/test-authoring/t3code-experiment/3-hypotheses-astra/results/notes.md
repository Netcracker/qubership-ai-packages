## Clarifications after plan registration

- The recount of D in H9 originally used raw rows. M25 D3 was excluded from clean findings
  because of a flaky test. M11 D4 and M12 D3 remain. H9 was not run.
- Before invoking the Go authors, one non-compiling mutation was replaced with a substitution of composition by uppercase only.
  The failure is saved in badgate.out. The held-out defect set did not change.
- For H2 and H3, after running the workers and before reading the answers and passing them to the judges,
  exact binary criteria were recorded in prompts/judge.txt. The two judges received the reports in different orders.
- The original wording and checksums were left unchanged. In the H4 table, Layer means
  both library methods. In the original patches, only 3 of 7 PRs use succeed.
- After the main runs, additional checks points and double were executed. They illustrate the mechanism
  and do not change the original criterion. In double, only Fee changes; the adapter bug existed earlier.
