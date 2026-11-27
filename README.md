# spanlint GitHub Action

Runs [spanlint](https://github.com/inormis/spanlint) in your workflow to check
that the GenAI telemetry your application exports matches the
[OpenTelemetry GenAI semantic conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/).

Give it OTLP JSON files, for example traces written by the OTel Collector's
file exporter during your integration tests. Each divergence from the
conventions shows up as a warning on the file, and the job summary lists the
number of findings per file.

## Usage

```yaml
- uses: inormis/spanlint-action@v1
  with:
    files: traces/**/*.json
```

The step fails when spanlint reports findings. To report without failing:

```yaml
- uses: inormis/spanlint-action@v1
  with:
    files: traces/**/*.json
    fail-on-findings: false
```

## Inputs

| Input | Default | Description |
|---|---|---|
| `files` | required | OTLP JSON or JSONL files. One path or glob per line, or several separated by spaces. `**` matches nested folders. |
| `version` | latest | spanlint version from PyPI, for example `0.2.0`. |
| `python-version` | `3.12` | Python used to run spanlint. The rest of your job keeps its own Python. |
| `fail-on-findings` | `true` | Fail the step when there are findings. |

## Outputs

| Output | Description |
|---|---|
| `findings` | Total number of findings across all files. |
| `files` | Number of files checked. |

## Example output

For [examples/meai-chat.json](examples/meai-chat.json), a span captured from
Microsoft.Extensions.AI that records `gen_ai.response.finish_reasons` as a
JSON string instead of a string array:

```
examples/meai-chat.json: 1 finding
  chat gpt-4o-mini: gen_ai.response.finish_reasons must be a string[] [gen_ai.response.finish_reasons.type]
1 finding in 1 file
```

## What gets checked

- required GenAI attributes, and attribute names that were renamed or removed
- the operation name and the span kind for each operation
- attribute types
- the legacy message and choice events
- the token and duration metrics

The rules themselves live in the spanlint repository. Its
[conformance dataset](https://github.com/inormis/spanlint/blob/main/docs/conformance/2026-11.md)
shows what they find across nine AI frameworks.

## License

Apache-2.0
