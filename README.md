# My AI Zero · Vote Audit

[한국어 안내](README.ko.md)

When six classifiers agree that “메모를 지우지 마” means **delete**, a stricter vote threshold cannot recover the intended meaning, **stop deletion**. Vote Audit helps you locate these cases in a CSV of Korean intent predictions.

This standalone Python tool grew out of an evaluation question in My AI Zero. It works offline with predictions you supply. It contains no trained model, private conversations or action executor.

## Try it

Use Python 3.10+ with the standard library. Run from the repository root. On Windows, replace `python` with `py -3.12` if needed.

```sh
python vote_audit.py examples/demo.csv
python -m unittest -v
```

The [eight examples](examples/demo.csv) use **handwritten synthetic votes** to illustrate failures. Compare the output with [expected.json](examples/expected.json). These numbers describe only the fixture.

| Minimum votes | Correct | Wrong | Held | False actions | Coverage | Accuracy on accepted cases |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 4 | 2 | 2 | 2 | 75% | 66.7% |
| 5 | 3 | 1 | 4 | 1 | 50% | 75% |
| 6 | 2 | 1 | 5 | 1 | 37.5% | 66.7% |

Raising the threshold to five blocks the false edit in K03 but also holds the correct stop in K02. K05 passes every threshold with the same incorrect deletion. In K07 all six predictions are wrong, yet their 3–3 split triggers abstention.

## Audit your own predictions

1. Copy the CSV header exactly. Use UTF-8, one unique opaque ID per row, a sentence, one reference label and six predictions. The sentence is for human inspection only.
2. Use the same five labels for the reference and each prediction.

| Label | Meaning |
|---|---|
| query | Ask for information |
| edit | Request an edit |
| delete | Request deletion |
| stop_edit | Withdraw or prohibit an edit |
| stop_delete | Withdraw or prohibit deletion |

3. Run `python vote_audit.py cases.csv > report.json`. Invalid inputs exit with status 2. Keep private inputs and reports outside the repository. Output includes case IDs, so avoid personal data in IDs.

## Interpret the report

- `all_wrong` lists cases where no vote matches the reference. `unanimous_wrong` is the subset with six identical predictions.
- For each threshold, correct count + number of wrong IDs + number of held IDs equals the case count. Ties are always held.
- `false_action` is a subset of wrong decisions where a query or stop becomes an edit or deletion. Review other errors too, including edit versus delete.
- Coverage is accepted cases divided by all cases. Accepted accuracy is correct divided by accepted, or null if all are held.

The tool evaluates categorical votes only. It cannot estimate real-world reliability from the fixture or authorize an action.

## Contributing

For a reproducible bug report, share a minimal synthetic CSV, Python version, expected result and actual output. Use invented text and IDs. Please include a regression test for changes to scoring.

## License

[MIT](LICENSE) covers the files in this release. The private My AI Zero model and training pipeline are outside this release.
